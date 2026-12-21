resource "aws_eks_cluster" "main" {
  name     = "${var.project_name}-dev-eks-cluster"
  role_arn = aws_iam_role.eks_cluster.arn
  version  = "1.37"

  vpc_config {
    subnet_ids = aws_subnet.private[*].id

    endpoint_private_access = true
    endpoint_public_access  = true

    public_access_cidrs = ["59.184.208.231/32"]
  }

  access_config {
    authentication_mode                         = "API_AND_CONFIG_MAP"
    bootstrap_cluster_creator_admin_permissions = true
  }

  tags = merge(local.common_tags, {
    Name      = "${var.project_name}-dev-eks-cluster"
    Component = "eks-control-plane"
  })

  depends_on = [
    aws_iam_role_policy_attachment.eks_cluster_policy
  ]
}