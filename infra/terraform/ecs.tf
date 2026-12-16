resource "aws_ecs_cluster" "main" {
  name = "${var.project_name}-cluster"
  tags = local.tags
}

resource "aws_cloudwatch_log_group" "api" {
  name              = "/ecs/${var.project_name}-api"
  retention_in_days = 14
  tags              = local.tags
}

resource "aws_cloudwatch_log_group" "ui" {
  name              = "/ecs/${var.project_name}-ui"
  retention_in_days = 14
  tags              = local.tags
}

# --- API Task Definition ---
resource "aws_ecs_task_definition" "api" {
  family                   = "${var.project_name}-api"
  requires_compatibilities = ["FARGATE"]
  network_mode             = "awsvpc"
  cpu                      = var.container_cpu
  memory                   = var.container_memory
  execution_role_arn       = aws_iam_role.ecs_execution.arn
  task_role_arn            = aws_iam_role.ecs_task.arn

  container_definitions = jsonencode([
    {
      name  = "api"
      image = "${aws_ecr_repository.api.repository_url}:latest"
      portMappings = [
        { containerPort = 8000, protocol = "tcp" }
      ]
      environment = [
        { name = "PYTHONPATH", value = "/app" },
        { name = "LOCAL_INDEX_DIR", value = "/app/local_index" },
        { name = "UPLOAD_DIR", value = "/tmp/uploads" },
        { name = "JOBS_FILE", value = "/tmp/jobs/jobs.json" },
        { name = "HF_HOME", value = "/tmp/hf_cache" }
      ]
      secrets = [
        { name = "USE_LOCAL_MOCK", valueFrom = "${aws_secretsmanager_secret.app.arn}:USE_LOCAL_MOCK::" },
        { name = "GROQ_API_KEY", valueFrom = "${aws_secretsmanager_secret.app.arn}:GROQ_API_KEY::" },
        { name = "GROQ_MODEL", valueFrom = "${aws_secretsmanager_secret.app.arn}:GROQ_MODEL::" },
        { name = "STORAGE_BACKEND", valueFrom = "${aws_secretsmanager_secret.app.arn}:STORAGE_BACKEND::" },
        { name = "S3_BUCKET", valueFrom = "${aws_secretsmanager_secret.app.arn}:S3_BUCKET::" },
        { name = "AWS_REGION", valueFrom = "${aws_secretsmanager_secret.app.arn}:AWS_REGION::" }
      ]
      logConfiguration = {
        logDriver = "awslogs"
        options = {
          awslogs-group         = aws_cloudwatch_log_group.api.name
          awslogs-region        = var.aws_region
          awslogs-stream-prefix = "api"
        }
      }
      essential = true
    }
  ])

  tags = local.tags
}

resource "aws_ecs_service" "api" {
  name            = "${var.project_name}-api"
  cluster         = aws_ecs_cluster.main.id
  task_definition = aws_ecs_task_definition.api.arn
  desired_count   = var.desired_count_api
  launch_type     = "FARGATE"

  network_configuration {
    subnets          = aws_subnet.public[*].id
    security_groups  = [aws_security_group.ecs_service.id]
    assign_public_ip = true
  }

  load_balancer {
    target_group_arn = aws_lb_target_group.api.arn
    container_name   = "api"
    container_port   = 8000
  }

  depends_on = [aws_lb_listener.http]
  tags       = local.tags
}

# --- UI Task Definition ---
resource "aws_ecs_task_definition" "ui" {
  family                   = "${var.project_name}-ui"
  requires_compatibilities = ["FARGATE"]
  network_mode             = "awsvpc"
  cpu                      = var.ui_cpu
  memory                   = var.ui_memory
  execution_role_arn       = aws_iam_role.ecs_execution.arn
  task_role_arn            = aws_iam_role.ecs_task.arn

  container_definitions = jsonencode([
    {
      name  = "ui"
      image = "${aws_ecr_repository.ui.repository_url}:latest"
      portMappings = [
        { containerPort = 8501, protocol = "tcp" }
      ]
      environment = [
        { name = "API_BASE_URL", value = "http://${aws_lb.main.dns_name}/api" }
      ]
      logConfiguration = {
        logDriver = "awslogs"
        options = {
          awslogs-group         = aws_cloudwatch_log_group.ui.name
          awslogs-region        = var.aws_region
          awslogs-stream-prefix = "ui"
        }
      }
      essential = true
    }
  ])

  tags = local.tags
}

resource "aws_ecs_service" "ui" {
  name            = "${var.project_name}-ui"
  cluster         = aws_ecs_cluster.main.id
  task_definition = aws_ecs_task_definition.ui.arn
  desired_count   = var.desired_count_ui
  launch_type     = "FARGATE"

  network_configuration {
    subnets          = aws_subnet.public[*].id
    security_groups  = [aws_security_group.ecs_service.id]
    assign_public_ip = true
  }

  load_balancer {
    target_group_arn = aws_lb_target_group.ui.arn
    container_name   = "ui"
    container_port   = 8501
  }

  depends_on = [aws_lb_listener.http]
  tags       = local.tags
}