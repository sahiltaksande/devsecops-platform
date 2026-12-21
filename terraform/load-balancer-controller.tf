
# AWS Load Balancer Controller IAM Policy
resource "aws_iam_policy" "load_balancer_controller" {
  name        = "${var.project_name}-dev-load-balancer-controller-policy"
  description = "IAM policy for AWS Load Balancer Controller"

  policy = file("${path.module}/load-balancer-controller-policy.json")

  tags = merge(local.common_tags, {
    Name      = "${var.project_name}-dev-load-balancer-controller-policy"
    Component = "load-balancer-controller"
  })
}

# IAM Role for AWS Load Balancer Controller (IRSA)
resource "aws_iam_role" "load_balancer_controller" {
  name = "${var.project_name}-dev-load-balancer-controller-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"

    Statement = [{
      Effect = "Allow"

      Principal = {
        Federated = aws_iam_openid_connect_provider.eks.arn
      }

      Action = "sts:AssumeRoleWithWebIdentity"

      Condition = {
        StringEquals = {
          "${replace(data.aws_eks_cluster.main.identity[0].oidc[0].issuer, "https://", "")}:aud" = "sts.amazonaws.com"

          "${replace(data.aws_eks_cluster.main.identity[0].oidc[0].issuer, "https://", "")}:sub" = "system:serviceaccount:kube-system:aws-load-balancer-controller"
        }
      }
    }]
  })

  tags = merge(local.common_tags, {
    Name      = "${var.project_name}-dev-load-balancer-controller-role"
    Component = "load-balancer-controller"
  })
}

# Attach IAM Policy to Controller Role
resource "aws_iam_role_policy_attachment" "load_balancer_controller" {
  role       = aws_iam_role.load_balancer_controller.name
  policy_arn = aws_iam_policy.load_balancer_controller.arn
}

# Output IAM Role ARN
output "load_balancer_controller_role_arn" {
  description = "IAM role ARN for AWS Load Balancer Controller"
  value       = aws_iam_role.load_balancer_controller.arn
}
