variable "vpc_cidr_block" {
  description = "The CIDR block for the VPC."
  type = string
}

variable "public_subnet_cidrs" {
  description = "List of CIDR blocks for public subnets."
  type = list(string)
}

variable "private_subnet_cidrs" {
  description = "List of CIDR blocks for private subnets."
  type = list(string)
}

variable "availability_zones" {
  description = "List of availability zones to deploy resources into."
  type = list(string)
  default = []
}

variable "enable_dns_support" {
  description = "Enable DNS support in the VPC."
  type = bool
  default = true
}

variable "enable_dns_hostnames" {
  description = "Enable DNS hostnames in the VPC."
  type = bool
  default = true
}