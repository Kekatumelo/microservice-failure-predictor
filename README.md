# Microservice Failure Prediction & Early-Warning System

**Status:** Work in Progress – Backend MVP Implemented  
**Primary Language:** Python  
**Project Type:** Distributed Systems / Backend Engineering / Machine Learning

## 1. Project Overview

I am developing a locally deployed, microservice-based application to investigate how operational telemetry can be used to identify patterns associated with impending microservice failures.

The project brings together several areas of computer science and applied mathematics:

- Backend development and REST APIs
- Microservice architecture and inter-service communication
- Relational database management
- Containerisation and infrastructure
- Distributed systems and observability
- Data analysis and machine learning
- Predictive modelling and early-warning systems

The application currently consists of three independent services:

1. Order Service
2. Inventory Service
3. Payments Service

Each service is built using FastAPI and maintains its own PostgreSQL database. The services communicate through HTTP requests and are containerised using Docker.

The current implementation establishes the backend environment that will eventually be used to investigate service reliability, collect operational telemetry and develop predictive models.

The project is being developed incrementally, with an emphasis on understanding the engineering concepts behind each implementation decision.

## 2. What I Am Trying to Achieve

The central question behind this project is:

**Can historical operational telemetry be used to identify warning signs of microservice failures before those failures occur?**

For example, increasing response latency, error rates, memory consumption or unusual request patterns may indicate deteriorating service performance.

I want to investigate how these measurements behave under normal operating conditions and simulated failure scenarios, and whether their patterns can be used to train a predictive model.

The intended final system will:

1. Run multiple interconnected microservices.
2. Collect operational telemetry from those services.
3. Store and analyse historical telemetry.
4. Simulate different service failure scenarios.
5. Develop and evaluate machine learning models for failure prediction.
6. Produce early warnings when observed behaviour resembles patterns associated with impending failures.

The goal is not simply to build a working application, but to understand how backend engineering, distributed systems, observability and applied machine learning contribute to building reliable software infrastructure.

## 3. Current Implementation

The initial backend MVP has been implemented and committed.

The application currently consists of three independent FastAPI services, each with its own PostgreSQL database.

### Order Service

Implemented functionality:

- [x] FastAPI application initialisation.
- [x] Pydantic request and response models.
- [x] PostgreSQL integration using SQLAlchemy ORM.
- [x] Automatic order ID generation.
- [x] `POST /orders` – create an order.
- [x] `GET /orders/{order_id}` – retrieve an order.
- [x] `PUT /orders/{order_id}/process` – process an order.
- [x] `PUT /orders/{order_id}/confirm` – confirm an order.
- [x] `PUT /orders/{order_id}/cancel` – cancel an order.
- [x] Basic order status transition handling.
- [x] HTTP communication with Inventory and Payments services.
- [x] Basic handling of downstream HTTP errors and connection failures.

The Order Service coordinates the basic order creation workflow by retrieving product information, requesting an inventory reservation and initiating a payment.

### Inventory Service

Implemented functionality:

- [x] FastAPI application initialisation.
- [x] Pydantic request and response models.
- [x] PostgreSQL integration using SQLAlchemy ORM.
- [x] `POST /inventory` – add products.
- [x] `GET /inventory/{product_id}` – retrieve product information.
- [x] `PUT /inventory/{product_id}/quantity` – update product quantities.
- [x] `DELETE /inventory/{product_id}` – delete products.
- [x] `POST /reservation` – reserve inventory for an order.
- [x] `POST /reservation/{order_id}/fulfil` – fulfil an inventory reservation.
- [x] `PATCH /reservations/{order_id}/release` – release an inventory reservation.
- [x] Basic checks for product availability and reservation quantities.

The reservation system distinguishes between stock being reserved and stock being physically deducted.

A reservation can have one of three states:

- `reserved`: stock is allocated but not yet deducted.
- `fulfilled`: the reserved quantity has been deducted from inventory.
- `released`: the reservation has been cancelled without deducting stock.

### Payments Service

Implemented functionality:

- [x] FastAPI application initialisation.
- [x] Pydantic request and response models.
- [x] PostgreSQL integration using SQLAlchemy ORM.
- [x] `POST /payments` – initiate a payment.
- [x] `GET /payments/{payment_id}` – retrieve a payment.
- [x] `GET /payments/order/{order_id}` – retrieve payments associated with an order.
- [x] `PUT /payments/{payment_id}/process` – process a payment.
- [x] `PUT /payments/{payment_id}/success` – confirm a successful payment.
- [x] `PUT /payments/{payment_id}/decline` – decline a payment.
- [x] `DELETE /payments/{payment_id}` – delete an unsuccessful payment.
- [x] Basic payment status transition validation.

The payment workflow uses the following states:

`pending → processing → successful`

Payments can also transition from pending or processing to declined.

### Service integration

The three services communicate through synchronous HTTP requests using HTTPX.

The basic order workflow is:

1. A client submits an order to the Order Service.
2. The Order Service creates the order and receives an automatically generated order ID.
3. The Order Service retrieves product information from Inventory.
4. Inventory reserves the requested quantity.
5. The Order Service calculates the payment amount using the product price and order quantity.
6. The Order Service sends a payment request to Payments.
7. Payments creates a pending payment record.

Payment processing and inventory fulfilment are currently managed through the individual service endpoints.

### Database architecture

Each microservice owns an independent PostgreSQL database.

| Service | Database |
|---|---|
| Order Service | Orders_db |
| Inventory Service | Inventory_db |
| Payments Service | Payments_db |

SQLAlchemy ORM is used to interact with the databases.

Database connections are configured through environment variables, with credentials kept outside the application source code.

## 4. Infrastructure and Containerisation

The three services and their respective PostgreSQL databases are containerised using Docker.

Docker Compose is used to manage the local multi-container environment.

Current infrastructure includes:

- [x] Dockerfiles for the three FastAPI services.
- [x] PostgreSQL 16 containers.
- [x] Docker Compose configuration.
- [x] Independent persistent database volumes.
- [x] Environment-based database configuration.
- [x] Internal container-to-container communication using Docker Compose service names.
- [x] Exposed service ports for local development and Swagger testing.

The local service endpoints are:

| Service | Local endpoint |
|---|---|
| Order Service | `http://localhost:8001` |
| Inventory Service | `http://localhost:8002` |
| Payments Service | `http://localhost:8003` |

Swagger UI is used to explore and test the individual APIs.

## 5. Concepts and Skills Applied So Far

### Python and object-oriented programming

- Functions, parameters and return values.
- Classes and objects.
- Type hints.
- Dictionaries and data structures.
- Exception handling.
- Working with external packages and imports.
- Organising application logic.

### HTTP and REST APIs

- Client-server communication.
- HTTP methods: GET, POST, PUT, PATCH and DELETE.
- API endpoints and path parameters.
- Request bodies and JSON.
- HTTP response codes.
- Request validation and response handling.
- Synchronous communication between services.

### FastAPI and Pydantic

- Defining API routes using decorators.
- Receiving and validating request bodies.
- Defining data models using Pydantic's `BaseModel`.
- Dependency injection.
- Database session management.
- Handling invalid requests and missing resources.
- Returning structured responses.

### Databases and SQLAlchemy

- Relational database fundamentals.
- PostgreSQL database configuration.
- Database-per-service architecture.
- SQLAlchemy ORM.
- Defining database models and tables.
- Creating and retrieving database records.
- Updating and deleting records.
- Automatic primary key generation.
- Database transactions and commits.
- Basic record locking and reservation management.

### Docker and infrastructure

- Writing Dockerfiles.
- Building Docker images.
- Running containers.
- Docker Compose orchestration.
- Container networking.
- Persistent database volumes.
- Environment variables and configuration.
- Inspecting container status and logs.

### Software engineering

- Breaking a larger application into independent services.
- Defining service responsibilities.
- Managing application state.
- Implementing basic status transitions.
- Handling downstream service failures.
- Debugging application and database errors.
- Evaluating implementation trade-offs.
- Documenting engineering decisions and limitations.

## 6. Tools and Technologies

### Currently implemented

| Technology | Purpose |
|---|---|
| Python | Primary programming language |
| FastAPI | Building REST APIs |
| Pydantic | Data modelling and request validation |
| SQLAlchemy | ORM and database interaction |
| PostgreSQL 16 | Persistent relational data storage |
| HTTPX | Inter-service HTTP communication |
| Docker | Application containerisation |
| Docker Compose | Local multi-container orchestration |
| Git and GitHub | Version control and project management |
| Visual Studio Code | Development environment |
| PowerShell | Command-line development |
| Swagger UI | API exploration and testing |

### Planned technologies

| Technology | Intended purpose |
|---|---|
| OpenTelemetry | Application instrumentation and telemetry collection |
| Prometheus | Metrics collection and storage |
| Python data analysis libraries | Telemetry processing and exploration |
| Scikit-learn | Predictive modelling and model evaluation |
| Grafana | Visualising operational metrics and monitoring service behaviour |

These are planned components and are not yet part of the completed backend implementation.

## 7. Development Roadmap

### Stage 1: Individual microservice development

- [x] Develop the Order Service.
- [x] Develop the Inventory Service.
- [x] Develop the Payments Service.
- [x] Implement basic CRUD functionality.
- [x] Introduce PostgreSQL databases.
- [x] Integrate SQLAlchemy ORM.
- [x] Implement basic status transitions.

### Stage 2: Microservice integration

- [x] Establish HTTP communication between services.
- [x] Connect Order Service to Inventory.
- [x] Connect Order Service to Payments.
- [x] Implement inventory reservation.
- [x] Implement basic payment initiation.
- [x] Implement inventory fulfilment and release.
- [ ] Expand end-to-end testing.
- [ ] Test service failure scenarios and partial failures.

### Stage 3: Containerisation and infrastructure

- [x] Containerise the three services.
- [x] Containerise the PostgreSQL databases.
- [x] Configure Docker Compose.
- [x] Configure persistent database volumes.
- [x] Establish internal Docker networking.
- [ ] Further test application behaviour under container and service failures.

### Stage 4: Observability and telemetry

- [ ] Introduce OpenTelemetry instrumentation.
- [ ] Collect request counts.
- [ ] Measure response latency.
- [ ] Collect error rates.
- [ ] Monitor CPU and memory utilisation.
- [ ] Configure Prometheus for metrics collection and storage.
- [ ] Explore visualising operational behaviour with Grafana.

### Stage 5: Failure simulation and data collection

- [ ] Introduce controlled service failure scenarios.
- [ ] Simulate increased latency and service unavailability.
- [ ] Collect telemetry under normal operating conditions.
- [ ] Collect telemetry during simulated failures.
- [ ] Construct a dataset suitable for exploratory analysis and predictive modelling.

### Stage 6: Predictive modelling

- [ ] Perform exploratory data analysis.
- [ ] Identify potentially useful predictive features.
- [ ] Engineer features from historical telemetry.
- [ ] Define the prediction target and failure prediction window.
- [ ] Train baseline machine learning models.
- [ ] Evaluate model performance.
- [ ] Investigate false positives and false negatives.
- [ ] Evaluate prediction lead time.

The intended prediction target is whether a microservice will experience a failure within a defined future window, initially targeting five minutes.

### Stage 7: Early-warning system

- [ ] Integrate the selected predictive model into an early-warning component.
- [ ] Generate warnings when telemetry indicates elevated failure risk.
- [ ] Test predictions under different operating conditions.
- [ ] Evaluate the usefulness and reliability of generated warnings.
- [ ] Document the architecture, implementation and experimental findings.

## 8. Engineering Decisions and Trade-offs

This project is being developed with an emphasis on understanding why particular engineering decisions are made.

Some of the decisions taken so far include:

- **Database-per-service:** each microservice maintains ownership of its own data.
- **Synchronous HTTP communication:** HTTPX is used to keep the initial service integration straightforward.
- **Docker Compose:** used to manage the local multi-service environment without introducing unnecessary orchestration infrastructure.
- **Separate inventory reservation and fulfilment:** stock is not physically deducted until a reservation is fulfilled.
- **Explicit status transitions:** orders and payments follow defined state changes rather than allowing arbitrary status updates.
- **Incremental implementation:** functionality is introduced in stages to keep the system understandable and testable.

The current implementation is an MVP rather than a production-ready distributed system.

For example, it does not yet implement distributed transaction management, automatic retry mechanisms, circuit breakers or fully automated compensation for partial service failures.

These are recognised limitations and potential areas for future investigation, rather than features being claimed as implemented.

## 9. How I Use AI During Development

I use ChatGPT as a learning assistant, debugging partner and code reviewer rather than as a substitute for understanding the implementation.

My approach includes:

- Using AI to clarify unfamiliar programming and software engineering concepts.
- Asking for explanations of framework behaviour, documentation and error messages.
- Working through implementation problems incrementally.
- Writing and modifying code, then requesting targeted feedback.
- Reviewing code for inconsistencies and potential defects.
- Exploring alternative implementations and understanding their trade-offs.
- Using AI to distinguish necessary functionality from unnecessary complexity.

For example, ChatGPT has helped me understand SQLAlchemy database sessions, PostgreSQL integration, Docker networking, HTTPX service communication, inventory reservation logic and payment status transitions.

I also use it to audit code across services to check that request payloads, endpoints and database interactions are consistent.

The objective is to develop the ability to independently understand, implement, debug and improve software systems while using AI productively as part of the engineering process.

## 10. Learning Objectives

This project is an opportunity to strengthen my understanding of:

- Backend and systems engineering.
- Distributed systems and service communication.
- Database design and data management.
- Containerisation and infrastructure.
- Software reliability and observability.
- Data engineering and telemetry processing.
- Applied mathematics and machine learning.

My academic background in Applied Mathematics and Computer Science provides a foundation for approaching these problems analytically.

I want to strengthen that foundation through practical implementation, experimentation and independent learning.

## 11. Current Project Status

The initial three-service backend MVP has been implemented and committed.

The application currently has three FastAPI services, three independent PostgreSQL databases and a Docker Compose environment.

The services support basic order creation, inventory reservation, payment initiation and status management.

The next major development milestone is introducing observability and telemetry so that service behaviour can be monitored under normal and simulated failure conditions.

This will provide the data foundation for the project's central objective: investigating whether machine learning can identify warning signs of impending microservice failures.

**The intended outcome is a locally deployed, observable microservice environment with a predictive early-warning component, supported by documented engineering decisions, experiments and model evaluation.**
