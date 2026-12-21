
data "aws_eks_cluster" "main" {
  name = "${var.project_name}-dev-eks-cluster"
}

data "tls_certificate" "eks" {
  url = data.aws_eks_cluster.main.identity[0].oidc[0].issuer
}

resource "aws_iam_openid_connect_provider" "eks" {
  url = data.aws_eks_cluster.main.identity[0].oidc[0].issuer

  client_id_list = ["sts.amazonaws.com"]

  thumbprint_list = [
    data.tls_certificate.eks.certificates[0].sha1_fingerprint
  ]

  tags = merge(local.common_tags, {
    Name = "${var.project_name}-eks-oidc-provider"
  })
}
