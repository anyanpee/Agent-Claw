output "vpc_id" {
  description = "The ID of the created VPC."
  value = aws_vpc.main.id
}

output "private_subnet_ids" {
  description = "A list of IDs of the created private subnets."
  value = aws_subnet.private[*].id
}