variable "vpc_cidr_block" {
  description = "The CIDR block for the VPC."
  type = string
}

variable "availability_zones" {
  description = "List of availability zones to deploy resources into."
  type = list(string)
  default = []
}

variable "public_subnet_cidrs" {
  description = "List of CIDR blocks for public subnets."
  type = list(string)
  default = []
}

variable "private_subnet_cidrs" {
  description = "List of CIDR blocks for private subnets."
  type = list(string)
  default = []
}

variable "cluster_name" {
  description = "A logical name for the VPC cluster."
  type = string
  default = "production_vpc"
}