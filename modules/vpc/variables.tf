variable "vpc_cidr_block" {
  description = "The CIDR block for the VPC."
  type = string
}

variable "project_name" {
  description = "A unique name tag for the project resources."
  type = string
}

variable "num_private_subnets" {
  description = "Number of private subnets to create."
  type = number
}

# Data source to fetch available AZs for robust deployment
data "aws_availability_zones" "available" {
  state = "available"
}