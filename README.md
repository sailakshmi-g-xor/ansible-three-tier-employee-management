# Employee Management System — AWS Three-Tier Deployment Using Ansible

## Project Overview

This project demonstrates the automated deployment of a three-tier Employee Management System on Amazon Web Services using Ansible.

The application provides employee CRUD operations, search, department filtering, employment status filtering, dashboard statistics and application health monitoring.

The infrastructure separates the web, application and database tiers using public and private subnets.

## Technology Stack

| Component | Technology |
|---|---|
| Cloud Platform | AWS |
| Infrastructure | EC2, VPC, Subnets, Security Groups |
| Configuration Management | Ansible |
| Operating System | Ubuntu 24.04 |
| Web Server | Nginx |
| Application Framework | Flask |
| WSGI Server | Gunicorn |
| Database | MongoDB 8.0 |
| Database Driver | PyMongo |
| Frontend | HTML, CSS, JavaScript |
| Forward Proxy | Squid |
| Secrets Management | Ansible Vault |
| Version Control | Git and GitHub |

## Architecture

The application follows a three-tier architecture:

Browser → Nginx → Flask/Gunicorn → MongoDB

The Ansible control node manages all three servers through SSH. Squid provides HTTP/HTTPS package-download access to private servers without requiring a NAT Gateway.

[View detailed architecture diagram](docs/architecture.md)

## Inventory Details

| Host | Private IP | Subnet | Responsibility |
|---|---|---|---|
| Control Node | 10.0.1.20 | Public | Ansible and Squid |
| web01 | 10.0.1.10 | Public | Nginx |
| app01 | 10.0.2.10 | Private | Flask and Gunicorn |
| db01 | 10.0.3.10 | Private | MongoDB |

## Ansible Roles

### Common

Configures server hostnames, installs common packages and configures APT proxy access for private servers.

### Database

Installs MongoDB, deploys database configuration, enables authentication and initializes administrator and application users.

### Application Server

Deploys Flask application files, creates a Python virtual environment, installs dependencies, configures environment variables and manages Gunicorn through systemd.

### Web Server

Installs Nginx, configures reverse proxy routing, validates configuration and checks end-to-end application health.

## Prerequisites

- Four Ubuntu 24.04 EC2 instances.
- Configured VPC, subnets, route tables and security groups.
- Ansible installed on the control node.
- SSH key-based access to all managed servers.
- Working Squid proxy for private server package downloads.
- Python 3 available on managed nodes.

## Deployment Instructions

1. Clone the repository onto the Ansible control node.
2. Update the inventory with the managed server IP addresses.
3. Configure the SSH private key path in ansible.cfg.
4. Create the encrypted Vault file using ansible-vault create.
5. Define vault_mongodb_admin_password and vault_mongodb_app_password.
6. Verify managed node connectivity.
7. Perform a playbook syntax check.
8. Execute the master deployment playbook.

Commands:

```bash
ansible all -m ping --ask-vault-pass

ansible-playbook site.yml --syntax-check --ask-vault-pass

ansible-playbook site.yml --ask-vault-pass
```

## Selective Deployment

```bash
ansible-playbook site.yml --tags common --ask-vault-pass

ansible-playbook site.yml --tags database --ask-vault-pass

ansible-playbook site.yml --tags application --ask-vault-pass

ansible-playbook site.yml --tags web --ask-vault-pass
```

## REST API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | / | Employee dashboard |
| GET | /api/employees | Retrieve employees |
| GET | /api/employees/EMP001 | Retrieve an employee |
| POST | /api/employees | Create employee |
| PUT | /api/employees/EMP001 | Update employee |
| DELETE | /api/employees/EMP001 | Delete employee |
| GET | /api/dashboard | Dashboard statistics |
| GET | /api/departments | Department information |
| GET | /health | Application and database health |

## Validation

Check application health:

```bash
curl http://10.0.1.10/health
```

Expected response:

```json
{
  "application": "healthy",
  "database": "connected",
  "status": "UP"
}
```

Execute the automated validation script, if included:

```bash
bash scripts/validate.sh
```

Validate network isolation by confirming that the web server can access the application server, the application server can access MongoDB and the web server cannot directly access MongoDB.

## Security Features

- Public and private subnet isolation.
- Security group-based access control.
- SSH key-based authentication.
- MongoDB authentication.
- Least-privilege application database user.
- Encrypted credentials using Ansible Vault.
- Restricted file permissions.
- Non-root application service account.
- Restricted forward proxy access.

## Ansible Concepts Demonstrated

- Static inventory
- Group variables
- Host variables
- Role defaults
- Reusable roles
- Jinja2 templates
- Handlers
- Conditional execution
- Registered variables
- Ansible Vault
- Tags
- Privilege escalation
- Idempotency
- Service management
- Automated validation

## Limitations and Future Enhancements

This application is intended for training and demonstration using fictional employee records.

Future enhancements include application authentication, role-based authorization, HTTPS, database TLS, CI/CD integration, centralized logging, monitoring, automated infrastructure provisioning and high availability.

## Author

Gajulapalli Sai Lakshmi
