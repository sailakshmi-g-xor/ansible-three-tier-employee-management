# Ansible Three-Tier Architecture

```mermaid
flowchart TB
    USER["Authorized User Browser"]

    subgraph AWS["AWS Cloud"]
        IGW["Internet Gateway"]

        subgraph VPC["VPC: 10.0.0.0/16"]

            subgraph PUBLIC["Public Subnet: 10.0.1.0/24"]
                WEB["Nginx Web Server<br/>10.0.1.10"]
                CONTROL["Ansible Control Node<br/>Squid Proxy<br/>10.0.1.20"]
            end

            subgraph APPNET["Private App Subnet: 10.0.2.0/24"]
                APP["Flask + Gunicorn<br/>10.0.2.10"]
            end

            subgraph DBNET["Private DB Subnet: 10.0.3.0/24"]
                DB["MongoDB<br/>10.0.3.10"]
            end

            WEB -->|HTTP 5000| APP
            APP -->|TCP 27017| DB

            CONTROL -.->|SSH 22| WEB
            CONTROL -.->|SSH 22| APP
            CONTROL -.->|SSH 22| DB

            APP -.->|Proxy 3128| CONTROL
            DB -.->|Proxy 3128| CONTROL

        end

        IGW --> WEB
        CONTROL --> IGW
    end

    USER -->|HTTP 80| IGW
```

## Networking

- VPC CIDR: 10.0.0.0/16
- Public subnet: 10.0.1.0/24
- Private application subnet: 10.0.2.0/24
- Private database subnet: 10.0.3.0/24
- Public route table: local route and Internet Gateway
- Private route table: local route only
- NAT Gateway: Not used
- Private package downloads: Squid HTTP/HTTPS forward proxy

## Application Flow

1. The browser sends an HTTP request to Nginx.
2. Nginx forwards the request to Gunicorn.
3. Gunicorn executes the Flask application.
4. Flask communicates with MongoDB using PyMongo.
5. MongoDB returns the requested data.
6. Flask returns an HTTP response through Nginx.

## Security

- Security group-based tier isolation.
- SSH key-based authentication.
- Private application and database servers.
- MongoDB authentication enabled.
- Restricted application database privileges.
- Ansible Vault for encrypted credentials.
- Dedicated non-root application service account.
- Restricted Squid proxy access.
- HTTP access restricted to authorized testing IPs.

## Limitations

This is a training environment using fictional data.
Application authentication, HTTPS, database TLS,
high availability and disaster recovery are not implemented.

