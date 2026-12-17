import os
import time
import logging
import requests
import yt_dlp
from azure.identity import DefaultAzureCredential
import logfire

logger = logging.getLogger("video-indexer")


class VideoIndexerService:
    def __init__(self):
        self.account_id = os.getenv("AZURE_VI_ACCOUNT_ID")
        self.location = os.getenv("AZURE_VI_LOCATION")
        self.subscription_id = os.getenv("AZURE_SUBSCRIPTION_ID")
        self.resource_group = os.getenv("AZURE_RESOURCE_GROUP")
        self.vi_name = os.getenv("AZURE_VI_NAME", "project-brand-guardian-001")
        self.credential = DefaultAzureCredential()

    def get_access_token(self):
        """Generates an ARM Access Token."""
        with logfire.span("vi.get_access_token"):
            try:
                token_object = self.credential.get_token("https://management.azure.com/.default")
                return token_object.token
            except Exception as e:
                logger.error(f"Failed to get Azure Token: {e}")
                logfire.error(f"Failed to get Azure Token: {e}")
                raise

    def get_account_token(self, arm_access_token):
        """Exchanges ARM token for Video Indexer Account Token."""
        with logfire.span("vi.get_account_token"):
            url = (
                f"https://management.azure.com/subscriptions/{self.subscription_id}"
                f"/resourceGroups/{self.resource_group}"
                f"/providers/Microsoft.VideoIndexer/accounts/{self.vi_name}"
                f"/generateAccessToken?api-version=2024-01-01"
            )
            headers = {"Authorization": f"Bearer {arm_access_token}"}
            payload = {"permissionType": "Contributor", "scope": "Account"}
            response = requests.post(url, headers=headers, json=payload)
            if response.status_code != 200:
                raise Exception(f"Failed to get VI Account Token: {response.text}")
            return response.json().get("accessToken")

    def download_youtube_video(self, url, output_path="temp_video.mp4"):
        """Downloads a YouTube video to a local file."""
        with logfire.span("vi.download_youtube_video", url=url, output_path=output_path):
            yt_opts = {
                "format": "best",
                "outtmpl": output_path,
                "quiet": True,
                "no_warnings": False,
                "extractor_args": {
                    "youtube": {
                        # android_vr and ios often bypass JS challenge / bot checks better than web
                        "player_client": ["android_vr", "ios", "tv"]
                    }
                },
                "http_headers": {
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
                },
            }

            # Optional cookies file (host or Docker)
            for p in ("backend/data/cookies.txt", "/app/backend/data/cookies.txt"):
                if os.path.exists(p):
                    yt_opts["cookiefile"] = p
                    logger.info(f"Using cookies file: {p}")
                    break

            try:
                with yt_dlp.YoutubeDL(yt_opts) as ydl:
                    ydl.download([url])
                logger.info(f"Download complete → {output_path}")
                logfire.info("YouTube download complete", output_path=output_path)
                return output_path
            except Exception as e:
                logfire.error(f"YouTube download failed: {e}")
                raise Exception(f"YouTube Download Failed: {str(e)}")

    def upload_video(self, video_path, video_name):
        """Upload a LOCAL FILE to Azure Video Indexer."""
        with logfire.span("vi.upload_video", video_path=video_path, video_name=video_name):
            arm_token = self.get_access_token()
            vi_token = self.get_account_token(arm_token)

            api_url = f"https://api.videoindexer.ai/{self.location}/Accounts/{self.account_id}/Videos"
            params = {
                "accessToken": vi_token,
                "name": video_name,
                "privacy": "Private",
                "indexingPreset": "Default",
            }

            logger.info(f"Uploading file {video_path} to azure...")

            with open(video_path, "rb") as video_file:
                files = {"file": video_file}
                response = requests.post(api_url, params=params, files=files)

            if response.status_code != 200:
                logfire.error(f"Azure upload failed: {response.text}")
                raise Exception(f"Azure Upload Failed: {response.text}")

            video_id = response.json().get("id")
            logfire.info("Azure VI upload complete", video_id=video_id)
            return video_id

    def wait_for_processing(self, video_id):
        """Polls status until complete."""
        with logfire.span("vi.wait_for_processing", video_id=video_id):
            logger.info(f"Waiting for video {video_id} to process...")
            while True:
                arm_token = self.get_access_token()
                vi_token = self.get_account_token(arm_token)

                url = (
                    f"https://api.videoindexer.ai/{self.location}/Accounts/{self.account_id}"
                    f"/Videos/{video_id}/Index"
                )
                params = {"accessToken": vi_token}
                response = requests.get(url, params=params)
                data = response.json()

                state = data.get("state")
                if state == "Processed":
                    logfire.info("Azure VI processing complete", video_id=video_id)
                    return data
                elif state == "Failed":
                    logfire.error("Azure VI processing failed", video_id=video_id)
                    raise Exception("Video Indexing Failed in Azure.")
                elif state == "Quarantined":
                    logfire.error("Azure VI processing quarantined", video_id=video_id)
                    raise Exception("Video Quarantined (Copyright/Content Policy Violation).")

                logger.info(f"Status: {state}... waiting 30s")
                time.sleep(30)

    def extract_data(self, vi_json):
        """Parses the VI JSON into our State format."""
        with logfire.span("vi.extract_data"):
            transcript_lines = []
            for v in vi_json.get("videos", []):
                for insight in v.get("insight", {}).get("transcript", []):
                    transcript_lines.append(insight.get("text"))

            ocr_lines = []
            for v in vi_json.get("videos", []):
                for insight in v.get("insight", {}).get("ocr", []):
                    ocr_lines.append(insight.get("text"))

            transcript = " ".join(t for t in transcript_lines if t)
            logfire.info(
                "Azure VI data extracted",
                transcript_chars=len(transcript),
                ocr_lines=len(ocr_lines),
            )
            return {
                "transcript": transcript,
                "ocr_text": ocr_lines,
                "video_metadata": {
                    "duration": vi_json.get("summarizedInsights", {})
                    .get("duration", {})
                    .get("seconds"),
                    "platform": "youtube",
                },
            }