# Chapter 17: Solution Architecture Document

Architecture decisions create value only when the people who design, build, secure, operate, and fund the solution can understand them. A **solution architecture document** (**SAD**) provides this shared view. It connects business goals, requirements, architectural decisions, delivery plans, operational responsibilities, and measurable outcomes into a single controlled document.

A useful SAD is more than a collection of diagrams. It explains why the solution is needed, how its major components work together, which assumptions and constraints influence the design, and how the organization will deliver and operate it. The document should be detailed enough to guide implementation while remaining clear to business and technical stakeholders.

In this chapter, you will learn how to structure and maintain a SAD, select the right architecture views, record important decisions, and support procurement activities. You will also compare the traditional **software development life cycle** (**SDLC**) with the **AI-driven development life cycle** (**AI-DLC**), learn how generative AI can accelerate documentation, and identify the additional artifacts needed when the solution includes generative AI or agentic AI.

You will explore the following topics:

- Purpose of the SAD
- Views of the SAD
- Structure of the SAD
- Lifecycle of the SAD
- SDLC and AI-DLC comparison
- SAD best practices and common pitfalls
- IT procurement documentation for a solution architecture
- Using generative AI for solution architecture documentation

By the end of this chapter, you will be able to create a SAD that communicates business context, architecture views, implementation guidance, operational needs, and decision history. You will also understand the architect's role in requests for information, proposals, and quotations, how AI-DLC changes delivery responsibilities, and how to use AI-assisted documentation without weakening factual review or accountability.

## Purpose of the SAD

Teams sometimes begin implementation before they have agreed on the overall architecture. The SAD addresses this gap by providing stakeholders with a shared view of the business need, solution boundaries, major components, key decisions, and delivery approach.

The SAD is vital for various stakeholders, including project managers, who rely on it to oversee project coordination and progress. Business analysts use it to align the project with business requirements. Technical teams, including developers and IT professionals, refer to it for implementing and maintaining the proposed solutions. Senior management utilizes the document to make informed strategic decisions. Finally, security and compliance teams, operations and SRE teams, and architecture review boards use the SAD document to evaluate security controls, compliance requirements, operational readiness, and alignment with architectural standards. Clients and sponsors may also review and approve it to confirm that the proposed solution addresses agreed business requirements.

The SAD helps to achieve the following goals:

- Communicate the end-to-end application solution to all stakeholders.
- Provide a high-level overview of the architecture and different views of the application design to address the application's service-quality requirements, such as reliability, security, performance, and scalability.
- Provide traceability of the solution back to the business requirements and assess how the application will meet all functional and **non-functional requirements** (**NFRs**).
- Provide all views of the solution required for design, building, testing, and implementation.
- Define the impacts of the solution for estimation, planning, and delivery purposes.
- Define the business continuity and operational practices required to keep the solution available and supportable after production launch.

A SAD defines the solution's purpose and goals and records constraints, assumptions, dependencies, and risks that implementation teams may otherwise overlook. You should write it in simple language that business stakeholders can understand while connecting the business context to the technical design. Good documentation also protects organizational knowledge when team members change.

For existing applications that need modernization, the SAD provides an abstract view of current and future architectures, along with a transition plan. The solutions architect understands the existing system dependencies and documents them to uncover any potential risk in advance. The migration plan helps businesses understand the tools and technologies required to operate the new system and allocate resources accordingly.

The solutions architect conducts various assessments during solution design by building a **proof of concept** (**POC**) or through market research. A SAD should list all architectural assessments and their impact, along with the chosen technology. A SAD presents a conceptual view of the solution design's current and target state and maintains a change record.

Treat the SAD as the approved architecture baseline, not as a static presentation created only at the start of a project. Link architecturally significant choices to **architecture decision records** (**ADRs**), requirements, risks, test evidence, and operational measures. This traceability helps a team understand not only what was designed, but why the decision was made and when it must be reviewed again.

Let's understand the various views of a SAD in the next section.

## Views of the SAD

The solutions architect evaluates the business and technical aspects of architecture design to take cognizance of all technical and non-technical user requirements. As illustrated in the following diagram, a holistic overview of the SAD comprises various views to cover different aspects derived from the business requirements:

![Figure 17.1 – SAD views](assets/fig_17_01.png)

*Figure 17.1 – SAD views*

Solution architects can use the **Unified Modeling Language** (**UML**), a standardized modeling language, to describe a system's structure and behavior, or use block diagrams to provide simpler architectural views. Diagrams can be created using Microsoft Visio or draw.io, with official cloud provider architecture icons where appropriate. Alternatively, Mermaid and PlantUML support diagrams as code, generating diagrams from text definitions. These definitions can be version-controlled, reviewed alongside implementation changes, and regenerated as the solution evolves, helping maintain the SAD as a living document.

These tools are widely recognized and help convey complex architectural concepts in an easily digestible format. Overall, the diagram should be easy to read and understandable to all business and technical stakeholders. A SAD should include the following views, wherever possible, to address everyone's needs:

- **Business view**: This view shows the business capabilities, outcomes, stakeholders, and value the solution must support. You can use capability maps, value streams, or high-level use cases to connect the proposed architecture to measurable business needs.
- **Logical view**: This view organizes the solution into logical domains, services, and components, along with their relationships, without tying them to a physical deployment. For a banking application, it may show identity, accounts, payments, loans, and notifications as separate business capabilities. These boundaries may later be implemented as modules, services, or managed platform capabilities based on the selected design.
- **Process view**: In Kruchten's 4+1 model, this view describes runtime behavior, including concurrency, communication, synchronization, and how the design supports performance and scalability. Use sequence or activity diagrams to show interactions between running processes, services, and workers. In a banking application, this might show how payment requests pass through queues, how multiple workers process them concurrently, and how access to shared resources is coordinated. Business workflows, such as loan approval or payment exception handling, belong in the scenarios or use-case view, which helps illustrate and validate the architecture ([https://www.cs.ubc.ca/~gregor/teaching/papers/4%2B1view-architecture.pdf](https://www.cs.ubc.ca/~gregor/teaching/papers/4%2B1view-architecture.pdf)).
- **Deployment view**: This presents how the application will work in production. It shows how system components, such as the network firewall, load balancer, application servers, and database, are connected. The solutions architect should create a simple block diagram that business users can understand. You can add more details to the UML deployment diagram to show various node components and their dependencies for technical users, such as the development and DevOps teams. The deployment view represents the physical layout of the system.
- **Implementation view**: Also called the development view, this view describes how the software is organized into modules, packages, repositories, and shared libraries. Include diagrams showing their responsibilities, dependencies, and boundaries to help development teams divide work and produce detailed designs. Record architectural styles and major technology decisions such as managed versus self-managed services or serverless functions versus containers with their rationale and trade-offs in an architecture decisions section, cross-referencing the relevant views. Detailed class diagrams can remain in supporting design documentation unless they are needed to explain an architectural concern.
- **Data view**: This view identifies the major data domains, their owners, authoritative systems of record, and how data flows between components and storage platforms. It describes data classification, access controls, retention and deletion requirements, lineage, and integrity controls, including requirements for reporting and analytics. Distinguish authoritative records from derived data, such as analytical aggregates, embeddings, and agent memory. Derived AI data should inherit applicable source access controls and retain source references and version or timestamp metadata to support traceability and freshness checks. Use conceptual data models and data-flow diagrams in the SAD; detailed table-level entity-relationship diagrams can remain in supporting design documentation.
- **Operational view**: This explains how the system will be maintained post-launch. Often, you define **service-level agreements** (**SLAs**), alerting and monitoring functionality, a disaster recovery plan, and a support plan for the system. The operational view also details how system maintenance will be carried out, such as deploying bug fixes, patching, backing up and recovering, and handling security incidents.

All the listed views ensure the SAD covers all aspects of the system and its stakeholders. You may include additional views – such as a physical architecture view, a network architecture view, or a security (controls) architecture view – per the stakeholders' requirements. As a solutions architect, you must understand how the system functions as a whole. Let's explore the structure of the SAD in more detail in the next section.

For a generative AI or agentic AI solution, add views that make model usage, trusted knowledge sources, memory, workflow state, tool access, human approval, evaluation, and audit boundaries visible. These views should complement the standard business, application, data, integration, security, deployment, and operational views rather than replace them.

## Structure of the SAD

The structure of the SAD can differ from project to project, depending on stakeholder requirements and the nature of the project. Your project could be creating a new product from the ground up, modernizing a legacy application, or moving the entire system to the cloud.

For each project, the SAD may differ based on stakeholder needs, solution scope, risk, and delivery approach. However, it should consider the relevant stakeholder views and include the sections shown in the following diagram.

![Figure 17.2 – Structure of a SAD](assets/fig_17_02.png)

*Figure 17.2 – Structure of a SAD*

In the preceding SAD structure, you can see sections that cover multiple aspects of solution architecture and design. The solutions architect may choose to add additional subsections or remove some sections based on the project requirements. For example, you can add another introduction section to discuss the document's purpose with a summary. For a transition project, you may add a subsection to present the existing architecture, compare it with the target architecture, and so on. Let's look into the details of each section.

### Solution overview

In the **solution overview** section, you briefly introduce the solution and describe how its major components work together at a high level. A simple block diagram is useful because it helps business and technical stakeholders understand the complete solution before they review the detailed architecture views. The following diagram illustrates the solution overview of an e-commerce platform:

![Figure 17.3 – Solution overview of an e-commerce platform](assets/fig_17_03.png)

*Figure 17.3 – Solution overview of an e-commerce platform*

The preceding diagram shows a typical e-commerce order and supply chain workflow. The process begins when a customer places an order through a website, mobile app, or online marketplace. At this stage, the customer-facing channel captures the order details, validates the selected products, and starts the checkout process. Customer service may also support customers by answering questions, assisting with order changes, or resolving issues throughout the purchase journey.

After the order is submitted, the system creates a sales order in the order management system. This sales order becomes the main business record for the transaction and triggers the fulfillment workflow. The system checks inventory data to confirm that the ordered products are available. If the products are in stock, the order can move forward. If inventory is unavailable, the system may notify the customer, suggest alternatives, delay fulfillment, or cancel part of the order based on business rules.

The order-processing layer handles the commercial and operational steps required before fulfillment. It processes the customer's payment, applies promotional codes, calculates taxes based on the customer's location and the items purchased, and prepares the order for shipment. These steps often involve integration with payment gateways, tax services, promotion engines, inventory systems, and logistics providers.

Once the order is ready, the fulfillment process begins. Warehouse or fulfillment systems pick, pack, and prepare the products for shipping. The transport or logistics component arranges delivery to the customer's location. When the shipment is created, the system sends a shipping notification to the customer, often including tracking information.

The solution also needs to handle exceptions after the order is placed. If the customer cancels the order before shipment, the cancellation workflow updates the order status, releases inventory, and reverses or adjusts payment if required. If the customer returns the product after delivery, the return workflow manages the return request, inventory update, refund, and customer notification.

At a high level, the solution overview helps you explain how customer channels, order management, inventory, payment, tax, fulfillment, shipping, notifications, cancellations, and returns work together to support the complete e-commerce order lifecycle.

Next, outline the solution overview with the following subsections:

- **Solution purpose**: This section outlines the specific business problem and the measurable outcomes that justify the solution. In the supply-chain scenario, manual order entry and delayed inventory updates can slow fulfillment, introduce order errors, and allow orders to be accepted for unavailable stock. The proposed solution automates order processing and checks inventory availability before confirming orders. Illustrative targets could include reducing average order-to-ship time by 30 percent and stock-out-related cancellations by 20 percent within six months of launch, measured against the pre-implementation baseline. Validate and agree these targets with business stakeholders.
- **Solution scope**: State what the proposed solution will and will not deliver. In this example, the scope includes order placement, payment, inventory checks, fulfillment, shipment notifications, cancellations, and defined return handling. It excludes unrelated capabilities such as loyalty campaign management and post-delivery customer surveys. Clear boundaries reduce assumptions during estimation and delivery.
- **Solution assumptions**: List all the assumptions made by the solutions architect while developing the solution. For example, in our scenario, the solution assumes a minimum network bandwidth availability to ensure real-time data processing. It also assumes the ability to integrate with various marketplaces and shipping carriers, and that customers have access to digital payment methods.
- **Solution constraints**: List the technical, business, regulatory, time, budget, and resource limits that shape the design. For an e-commerce solution, this may include privacy obligations for customer data and PCI DSS requirements for environments that store, process, or transmit payment account data. Constraints may also include a fixed delivery date, limited integration capability in a legacy system, or a requirement to keep data within an approved jurisdiction.
- **Solution dependencies**: List all upstream and downstream dependencies. For example, an e-commerce website must communicate with a shipping carrier, such as UPS or FedEx, to ship packages to customers. The solution depends on real-time inventory data from the inventory management system for accurate order processing. It requires integration with payment gateways for financial transactions.
- **Key architecture decisions**: List significant problem statements and proposed solutions. Describe the pros and cons of each option, why a particular decision was made, and the rationale behind it. For example, let's consider using a cloud-based platform for scalability. It was chosen for its ability to handle varying order volumes and its lower upfront capital investment. The trade-off is a continuous operational expense. Another decision could be to adopt an API-first approach to integration. This was selected to ensure flexibility and the ease of integrating with a variety of partners and services. However, this increases the complexity of API management.

Use an ADR for each decision that materially affects structure, quality attributes, dependencies, interfaces, or delivery practices. A concise ADR records the context, options considered, decision, consequences, owner, status, and date. After an ADR is accepted, preserve it as decision history. If the team later changes direction, create a new ADR that supersedes the earlier decision instead of silently rewriting the original rationale.

After presenting the solution overview, relate it to the business context. In the next section, let's look at the business context view in more detail.

### Business context

In the **business context** section, the solutions architect must provide a high-level overview of the business capabilities and requirements the solution will address. This section only contains an abstract view of requirements. Detailed requirements need to be documented in a separate document. You can provide a link to the detailed requirements document here. You should include the following primary subsections:

- **Business capabilities**: Briefly describe the business capabilities for which the solution is being designed. Make sure to include the benefits of the capabilities and how they will address customer needs.
- **Key business requirements**: List all key business concerns the solution will address. Provide a high-level view of key requirements and add a reference to the detailed requirements document.
- **Key business processes**: Solutions architects should show key processes with a business process diagram. The following diagram illustrates a simplified view of an e-commerce application business process model:

![Figure 17.4 – Business process diagram of an e-commerce platform](assets/fig_17_04.png)

*Figure 17.4 – Business process diagram of an e-commerce platform*

- **Business stakeholders**: List stakeholders directly or indirectly impacted by the project. This includes sponsors, developers, end users, vendors, and partners.
- **NFRs**: Solutions architects should emphasize NFRs, which business users and development teams often overlook. At a high level, an NFR should include:
  - **Scalability**: How should the application scale with demand? For example, the order API may need to grow from 1,000 to 10,000 requests per second during a seasonal sales event.
  - **Availability and reliability**: What availability, recovery time, and recovery point targets does the business require? In a 30-day month, 99.9 percent availability allows about 43.8 minutes of downtime, while 99.99 percent availability allows about 4.3 minutes of downtime.
  - **Performance**: What response time, throughput, and tail latency must the solution meet? For example, require the product catalog to respond within three seconds at p95 during peak load.
  - **Portability**: Which platforms must the solution support, and how much change is acceptable when it moves between them? For example, the mobile experience may need to support current iOS and Android versions while sharing approved APIs and business rules.
  - **Capacity**: What is the maximum workload that an application can handle, such as the maximum number of users, request volume, expected response time, and application load?

The conceptual view provides a useful system overview for both business and technical stakeholders. Let's examine it in more detail.

### Conceptual solution overview

The conceptual solution overview section provides an abstract-level diagram that captures the big-picture view of the whole solution, including both business and technical aspects. It provides a basis for analysis and trade-off studies, allowing you to refine the architecture in sufficient detail to support solution design and implementation.

The following diagram illustrates a conceptual architecture diagram of an e-commerce platform:

![Figure 17.5 – Conceptual architecture diagram of an e-commerce platform](assets/fig_17_05.png)

*Figure 17.5 – Conceptual architecture diagram of an e-commerce platform*

In this architecture, customers interact with the e-commerce platform through multiple channels, such as a mobile app, a user website, a storefront, and a point-of-sale application. These channels send requests through an API gateway, which acts as the main entry point into the backend services. The API gateway routes requests to services such as account, shipping, and inventory. Each service owns its business capability and stores its data in a dedicated database.

You can extend this architecture by adding an Agentic AI layer between the customer-facing channels, operational systems, and backend services. This layer does not replace the existing services. Instead, it helps coordinate intelligent workflows across them. For example, an order support agent can check account details, review shipping status, inspect inventory availability, and recommend the next best action when a customer asks, "Where is my order?" or "Can I change my delivery address?"

The Agentic AI layer can include an orchestrator agent, task-specific agents, tools, memory, policy controls, and human approval gates. The orchestrator agent receives a user or business request, understands the goal, selects the right tools, and coordinates calls to backend APIs. Task-specific agents can support use cases such as customer support, order exception handling, inventory replenishment, product recommendations, fraud review, and return processing.

For example, if a customer wants to return an item, the agentic layer can retrieve the order record, check return eligibility, inspect shipping status, apply return policy rules, generate a return authorization, and notify the customer. If the return is high-value or violates a policy rule, the workflow can pause and route the case to a human reviewer. This keeps the system useful while preserving business control.

From an architecture perspective, the agentic AI layer should be designed with clear boundaries. It should access backend systems through approved APIs, use scoped permissions, log every tool call, and enforce security policies before taking action. The agent should not directly modify account, shipping, or inventory data without validation, authorization, and audit logging.

At a conceptual level, this layer helps the e-commerce platform move beyond simple request-response workflows. It enables intelligent coordination across services while keeping core business systems, data ownership, and governance controls intact. This is especially useful when the business process crosses multiple systems and requires reasoning, retrieval, tool use, and human review.

### Solution architecture

The **solution architecture** section dives deep into each part of the architecture. It provides various views that the technical team can use to create a detailed design and implement the solution. These views could target other user groups, such as developers, infrastructure engineers, DevOps engineers, security engineers, and **user experience** (**UX**) designers.

Let's examine the following major subsections.

#### Information architecture

**Information architecture** explains how users find, understand, and move through information. It may include navigation, taxonomy, labels, content relationships, and search behavior. For an e-commerce website, the following diagram shows a simple navigation structure that helps users reach key product and account pages:

![Figure 17.6 – Information architecture diagram of an e-commerce platform](assets/fig_17_06.png)

*Figure 17.6 – Information architecture diagram of an e-commerce platform*

Solutions architects can add website navigation and taxonomy details, or a high-level wireframe that UX designers can refine.

#### Application architecture

This section targets the development team. It provides more implementation details for a software architect or a development team to build a detailed design. The following diagram shows the application architecture for an e-commerce website, with technology building blocks such as caching, networking, content distribution, and data storage:

![Figure 17.7 – Application architecture diagram of an e-commerce platform](assets/fig_17_07.png)

*Figure 17.7 – Application architecture diagram of an e-commerce platform*

As shown in the preceding diagram, you need to list the components of the application architecture required for a cloud-based e-commerce platform to deliver the desired online shopping experience. These components include:

- **User interaction**: Customers interact with the e-commerce platform through a web or mobile interface. Use **Transport Layer Security** (**TLS**) to protect data exchanged between the client, edge services, and application endpoints.
- **Content delivery**: Amazon CloudFront, a **content delivery network** (**CDN**), efficiently serves static content such as images, stylesheets, and client-side scripts to users. It reduces latency by caching content closer to the user's location.
- **Domain name system (DNS)**: Amazon Route 53 is used for DNS management, routing user requests to the most appropriate endpoints, such as CloudFront distributions or application load balancers.
- **Application processing**: Within the **Virtual Private Cloud** (**VPC**), the e-commerce application service processes dynamic requests, such as rendering pages based on user profiles and shopping history. A product recommendation service within the VPC offers personalized product suggestions to users based on their behavior and preferences.
- **Caching mechanism**: Amazon ElastiCache is used to speed up data retrieval by caching frequently accessed data, such as session state and frequently viewed product information. This reduces the load on the backend databases and improves the application's response time.
- **Data storage and processing**: A cart checkout service manages user cart interactions and transactions. Catalog and session data can be cached for low-latency access. A managed search service such as Amazon OpenSearch Service can support product discovery and catalog search.
- **User profile and operational data**: Amazon DynamoDB can store user profiles, session-related records, and other high-scale operational data that fits a key-value or document access pattern. Financial transactions or records that require relational constraints may instead use an ACID-compliant relational database. The SAD should explain the access pattern and the source-of-truth decision rather than assigning every data type to a single store.
- **Data logging and observability**: Amazon S3 can retain clickstream data, product interaction events, and long-term log archives for analysis. Operational logs, metrics, and traces should flow through an observability platform so teams can detect failures and investigate production behavior.

For modernization, show the current, transition, and target application states, along with the disposition of each capability.

#### Data architecture

**Data architecture** explains systems of record, domains, ownership, models, flows, quality, lineage, retention, consistency, and access. Use an entity-relationship diagram for relational data, and add event schemas, object stores, analytical stores, or vector indexes when relevant. The following example shows a relational model:

![Figure 17.8 – Entity-relationship diagram of an e-commerce platform](assets/fig_17_08.png)

*Figure 17.8 – Entity-relationship diagram of an e-commerce platform*

> **Note:** An **entity-relationship diagram** (**ERD**) is a visual representation of entities (which typically correspond to database tables) and the relationships between them. It is a graphical tool used in database design to illustrate the logical structure of databases. The preceding diagram is an example of an ERD for an order-processing system.

The ERD illustrates the relationship between events and the orders processed within the system. Here are the components and their relationships:

- **Event entity**: Represents an occurrence or action within the system, with attributes such as `Event_ID` (primary key), `Event_Type`, `Event_Name`, and `Event_Loc`. These attributes might detail what the event is, where it took place, and other characteristics.
- **Order entity**: Represents a customer order, with attributes including `Order_ID` (primary key), `Order_Number`, `Order_Type`, `Order_Quantity`, `Order_Date`, and `Ship_Address`. These attributes store information specific to each order, such as the quantity ordered, shipping details, and the order placement date.
- **Order_Processing entity**: This serves as an associative entity (or junction table) that connects Events to Orders, indicating that an event will lead to order processing. It has its own primary key (`Processing_EventID`) and includes the foreign keys `Event_ID` and `Order_ID`, which link to the Event and Order entities, respectively. The presence of the `Order_Event_date` attribute suggests that it also records when an Event resulted in an Order being processed.

The lines between the entities represent the relationships. In this ERD, the crow's foot notation at the ends of the relationship lines indicates "many," while the single line indicates "one," denoting the cardinality of the relationships.

In this section, you will identify all data objects that need to be considered during application development.

If the solution uses generative AI, also document the origin, classification, ownership, freshness, and permitted use of training, fine-tuning, retrieval, evaluation, and memory data. Show where `embeddings` and `indexes` are created, how permissions are preserved during retrieval, and which system remains the source of truth.

#### Integration architecture

**Integration architecture** refers to the broader framework that enables different software applications, systems, and services to communicate and work together effectively. It involves designing and implementing methods and middleware that facilitate the exchange of data and processes across diverse systems within an organization or between an organization and external parties. This section mainly targets vendors, partners, and other teams. For example, the following diagram shows all the integration points with other systems in an e-commerce application:

![Figure 17.9 – Integration architecture diagram of an e-commerce platform](assets/fig_17_09.png)

*Figure 17.9 – Integration architecture diagram of an e-commerce platform*

The integration architecture section lists all upstream systems that provide data to your application. Any platforms, services, or databases that your application receives data from are listed here, along with the nature of the data flows and details of the downstream systems to which your application sends data. This could include other applications, databases, or services that rely on data produced or processed by your application. You need to list all system dependencies on your application.

For an agentic AI solution, this view should also identify tool gateways, approved agent skills, APIs, event contracts, **Model Context Protocol** (**MCP**) servers, and **Agent2Agent** (**A2A**) connections, as well as their use cases. Record identity delegation, input and output schemas, timeout behavior, rate limits, idempotency, ownership, and the business state each integration can change.

#### Infrastructure architecture

**Infrastructure architecture** shows where and how the solution runs, including regions, availability zones, networks, connectivity, compute, storage, managed services, and scaling boundaries. This view supports platform, security, and operations teams.

For example, the following figure illustrates the production deployment diagram for an e-commerce application. You can produce a separate diagram for other environments, such as the development, **quality assurance** (**QA**), and **user acceptance testing** (**UAT**) environments:

![Figure 17.10 – Deployment diagram of an e-commerce platform](assets/fig_17_10.png)

*Figure 17.10 – Deployment diagram of an e-commerce platform*

Document topology and configuration choices that affect quality attributes and operations. Include managed services, containers, serverless, gateways, queues, and observability where relevant.

#### Security architecture

This section includes all the security and compliance aspects of the application, including:

- **Identity and access management** (**IAM**) such as **Active Directory** (**AD**), user authentication, and authorization management
- Infrastructure security such as the firewall configuration, **intrusion prevention system** (**IPS**), **intrusion detection system** (**IDS**), and antivirus software
- Application security such as **web application firewalls** (**WAFs**) and **distributed denial of service** (**DDoS**) protection
- Data security at rest and in transit using encryption, TLS, managed keys, certificate lifecycle controls, and approved cryptographic standards

Overall, the solutions architect can include an application security threat model to identify potential vulnerabilities, such as **cross-site scripting** (**XSS**) and **SQL injection** (**SQLi**), and plan to protect the application against these threats.

For generative AI or agentic AI, extend the threat model to models, retrieval, memory, tools, agent links, approvals, and evaluations. Mark untrusted inputs, delegated identities, and state-changing actions.

### Solution delivery

The solution delivery section explains how the solution will be developed, tested, migrated, deployed, and transitioned into operation. It identifies responsibilities, dependencies, acceptance criteria, and the controls required for a successful release. It can include the following subsections:

- **Development**: Describe the development approach, tools, programming languages, repositories, versioning, branching, and code review practices. Define development and test environment requirements, coding standards, and dependency management. Cross-reference the architecture decisions that explain significant technology choices.
- **Testing and validation**: Define the strategy for functional, integration, performance, security, resilience, and **UAT.** Identify test environments, test data requirements, responsibilities, and entry and exit criteria. Explain how results demonstrate that the solution meets business requirements and operational expectations.
- **Data migration**: Define the migration scope, source and target systems, data objects, formats, mappings, cleansing requirements, and migration tools. Describe initial transfers and any ongoing synchronization needed during transition. Include migration rehearsals, reconciliation, security controls, and acceptance criteria for data completeness and accuracy.
- **Deployment**: Describe the build and deployment pipelines, infrastructure provisioning, configuration management, artifact promotion, and release approvals. Explain how releases progress through environments, how deployment health is checked, and how failed deployments are recovered. Identify responsible teams and cross-reference supporting deployment procedures.
- **Transition and cutover**: Specify whether the transition uses a big-bang, phased, or coexistence approach. Define system responsibilities and authoritative data sources during coexistence, together with synchronization arrangements. Include cutover sequencing, business communications, readiness checks, go/no-go authority, rollback triggers, and recovery procedures. Explain how transactions created after cutover will be handled if rollback is required.
- **Operational handover**: Define production support ownership, monitoring, alerting, service-level objectives, incident procedures, backup and recovery arrangements, and operational runbooks. Include knowledge transfer, support training, and a stabilization period with clear criteria for transferring responsibility to the operations team.
- **Application decommissioning**: Identify the legacy applications, infrastructure, interfaces, and scheduled jobs to be retired, with owners and timelines. Make retirement dependent on replacement acceptance, successful data reconciliation, resolved dependencies, and stable operations. Address retention obligations, archival access, contract termination, access revocation, and secure disposal. Decommissioning follows these readiness criteria rather than whether the project has already achieved its expected ROI.

For generative AI and agentic AI applications, the delivery section should identify versioned prompts, agent instructions, policies, tool schemas, retrieval configurations, model-routing rules, evaluation datasets, approval gates, and rollback procedures. *Chapter 14* explains how these artifacts move through a governed DevOps pipeline.

The SAD records the development and delivery approach but does not replace detailed software design. Class diagrams, algorithms, interface specifications, and implementation-level decisions should remain in the appropriate engineering artifacts and be linked from the SAD when they provide supporting evidence.

### Solution management

The solution management section focuses on production support and ongoing maintenance across production and non-production environments. It covers monitoring, incident management, user onboarding, support, and recovery processes for the operations team. Address the following areas:

- Operational management, such as system patching and upgrades of dev, test, staging, and prod environments
- Tools to manage application upgrades and new releases
- Tools to manage system infrastructure
- System monitoring and alerts; operations dashboard
- Production support, SLA, and incident management
- Disaster recovery and **business continuity planning** (**BCP**)

For AI-enabled solutions, include operational metrics such as end-to-end task success, retrieval quality, tool-call failures, human escalations, model and tool latency, cost per completed task, policy violations, and evaluation results. The SAD should name the operational owner and link to dashboards, runbooks, incident procedures, and model- or agent-retirement criteria.

A solutions architect must research and collect data to validate the proposed solution during the design phase. Such additional details can be put in the *Appendix* section. Let's learn more about the Appendix section of a SAD.

### Appendix section of the SAD

The SAD also includes an **appendix** containing evidence that supports the architecture and solution choices. The solutions architect can include open issues and research data, such as POC outcomes, tool comparisons, and vendor and partner information.

For an AI-enabled solution, the appendix can include model evaluations, prompt and policy versions, retrieval test results, tool contracts, model cards, data lineage, threat model evidence, red team findings, and approval matrices. Keep rapidly changing artifacts in controlled repositories and link to the approved version from the SAD.

So now you know the SAD structure and its main sections. A SAD should include the sections relevant to the organization and project; the solutions architect may omit or add sections when requirements differ. Continue to update the SAD as the solution evolves and look for opportunities to improve it. Well-defined SADs provide clearer implementation guidance and reduce delivery risk.

A SAD is a living document created during the initial stages and updated as the application evolves. Let's now look at the SAD lifecycle.

## Lifecycle of the SAD

The lifecycle of a SAD aligns with the different phases of a project's lifecycle. Earlier in this chapter, you explored the various sections of the SAD, each created at distinct stages. The SAD lifecycle typically includes the following phases:

![Figure 17.11 – SAD lifecycle](assets/fig_17_11.png)

*Figure 17.11 – SAD lifecycle*

Let's look at the phases in the SAD lifecycle, shown in the preceding diagram, in more detail:

1. **Initiation**: The initiation phase is when the need for a SAD is recognized, typically at the project's conception. This phase defines objectives, such as outlining the software architecture for a new enterprise application. This step sets the direction and scope for the document, ensuring it aligns with the project's goals and stakeholder expectations.
2. **Gathering requirements**: In this crucial phase, detailed requirements are collected from key stakeholders. For a retail e-commerce platform, this might involve gathering insights on user experience, payment processing, and inventory management. This phase ensures that the SAD addresses all critical aspects of the project.
3. **Drafting**: The drafting phase involves creating the initial version of the SAD. This document might detail the architecture of a cloud-based system, specifying the use of certain AWS services, database schemas, and security protocols. This draft serves as the blueprint for the project's technical implementation.
4. **Review and feedback**: Once the draft is prepared, it is shared with stakeholders for review and feedback. In a healthcare management system, clinicians, IT staff, and administrative personnel might provide feedback on aspects such as patient data flow and compliance with health regulations.
5. **Finalization**: After incorporating feedback, the SAD is finalized. This might involve adjusting a network architecture to improve data flow efficiency based on stakeholder input.
6. **Implementation**: The finalized document guides the project's implementation. For instance, developers and project managers use the SAD to ensure alignment with the planned architecture and technology stack in a software development project.
7. **Maintenance**: Over time, the SAD is revisited and updated to reflect technological changes, business objectives, or external factors. For example, introducing new data privacy laws might necessitate updates to the SAD to ensure continued compliance.

A practical way to maintain this lifecycle is to keep the SAD within the engineering workflow. Version the document, assign an owner, require architecture review for significant changes, and update diagrams and traceability links as part of the same release or change process. The deployed system, approved decisions, and documentation should not drift into three different versions of the truth.

### Extending the SDLC with AI-driven development

The traditional SDLC organizes how you plan, design, build, test, deploy, and operate software. People lead each activity, while development tools support their work. This discipline remains essential because it provides defined responsibilities, quality gates, security reviews, evidence of delivery, and operational ownership.

Some organizations use AI-DLC to describe a delivery approach that integrates AI assistants and agents throughout the software workflow. An AI agent may analyze business intent, ask clarification questions, draft requirements, propose architecture options, generate code, prepare tests, create infrastructure definitions, and assist with deployment. People remain responsible for validating requirements, approving architecture decisions, reviewing generated artifacts, accepting risk, and authorizing production changes.

AI-DLC is an emerging approach, not a universally standardized replacement for the SDLC. It changes how teams execute lifecycle activities while retaining the controls that make software safe and supportable. You should also distinguish AI-driven software development from the lifecycle of an AI application. The first uses AI to help create software. The second governs the models, data, prompts, retrieval, tools, evaluations, and operational behavior of the AI system being delivered.

AWS's original **AI-Driven Development Lifecycle** (**AI-DLC**) approach organizes delivery into **inception**, **construction**, **and operations**. During inception, AI helps translate business intent into requirements, user stories, and planned units of work for the team to validate. During construction, it uses validated context to propose designs, generate code and tests, and support verification. During operations, it assists with deployment, monitoring, and maintenance under team oversight. Across these phases, people validate AI-generated outputs and retain responsibility for consequential decisions. Refer to the AWS blog for details: [https://aws.amazon.com/blogs/devops/ai-driven-development-life-cycle/](https://aws.amazon.com/blogs/devops/ai-driven-development-life-cycle/).

The following comparison shows how responsibilities and documentation change when AI becomes an active participant in software delivery.

| **Delivery area** | **Traditional SDLC** | **AI-Driven Development Life Cycle** |
| --- | --- | --- |
| Primary execution | People perform most analysis, design, coding, testing, and documentation activities. | AI prepares plans and artifacts, while people provide context, validation, and approval. |
| Requirements | Product owners and analysts document requirements through workshops and reviews. | AI drafts requirements, identifies gaps, and asks clarification questions for stakeholder validation. |
| Architecture | Architects evaluate options, create views, and record decisions. | AI proposes options and drafts artifacts, while the architect verifies facts, trade-offs, risks, and decisions. |
| Implementati on | Developers write and review application and infrastructure code. | AI generates or modifies code from approved plans, while developers review security, quality, and maintainability. |
| Testing | Teams create and execute functional, integration, security, and performance tests. | AI can generate and run tests, while teams define acceptance criteria and investigate unexpected results. |
| Documentati on | Teams manually update requirements, designs, runbooks, and release records. | AI drafts and updates artifacts from approved sources, with traceability, version control, and human review. |
| Operations | Operations teams monitor systems and respond through established processes and runbooks. | AI can summarize incidents and recommend actions, while governed workflows control remediation and production changes. |

*Table 17.1 – Traditional SDLC and AI-DLC comparison*

As shown in the preceding table, AI-DLC changes who prepares the first version of many delivery artifacts, but it does not transfer accountability to the AI system. Your SAD should identify which activities are AI-assisted, which generated artifacts require human approval, what evidence supports them, and who owns the final decision. *Chapter 14* explains how these controls are implemented through versioned pipelines, automated tests, deployment gates, observability, and production feedback.

Let's now look at some of the best practices and pitfalls to avoid when producing SADs.

## SAD best practices and common pitfalls

Effective SAD management starts with clear, concise language and regular stakeholder involvement. Keep the document current as the project changes and align it with business and technical requirements. The architecture should also support the organization's broader business goals.

Common pitfalls include overcomplicating the architecture, making the document too rigid to adapt to changes in project scope or objectives, and failing to engage stakeholders. These issues can misalign the architecture with actual business needs.

Poor documentation can also lead to misunderstandings, implementation errors, and delivery problems. Address these issues early to keep the architecture useful throughout the project.

Use a layered documentation approach. Keep the SAD focused on business context, system boundaries, major views, quality attributes, risks, and decisions. Link to detailed API specifications, infrastructure code, data models, runbooks, security evidence, and evaluation reports. This keeps the core document readable while allowing technical evidence to evolve under version control.

In addition to the SAD, solution architecture work often includes procurement activities documented through a **request for x** (**RFx**). Let's become familiar with RFx documents.

## IT procurement documentation for a solution architecture

IT procurement documents are often known as RFx documents. RFx covers several formal request processes: **requests for information** (**RFIs**), **requests for proposals** (**RFPs**), and **requests for quotations** (**RFQs**).

Solutions architects are often involved in the procurement process, either leading it or providing input. These procurements may involve outsourcing, contracting, procuring software such as databases or development tools, or purchasing SaaS solutions.

As these documents can be highly technical and will likely have a broad, long-term impact, the solutions architect needs to provide input by responding to any procurement requirements.

Let's examine the differences among the RFx documents:

- **RFI**: An RFI is used early in the procurement process to gather information from vendors before the buyer selects an approach. It collects supplier capabilities in a consistent format so the buyer can compare options and shortlist vendors for the next stage. For example, let's say a company is exploring the market to identify **learning management systems** (**LMSs**) that meet its training needs. The company issues an RFI to collect detailed information about the functionalities, integration capabilities, and user experiences of the available LMS platforms.
- **RFP**: An RFP asks vendors to propose how they will meet defined business outcomes, requirements, evaluation criteria, and contractual expectations. An organization may issue it after an RFI, but an RFI is not a required first step. For example, a government agency upgrading its IT environment can ask vendors to propose the architecture, migration approach, timeline, controls, support model, and cost.
- **RFQ**: In this process, buyers narrow down the requirements compared to the RFP and list the exact requirements for work, equipment, and supplies. Suppliers must provide a cost for the listed requirements, and the buyer can choose the best quote to award the contract to. For example, say a technology startup is preparing to scale its IT infrastructure to accommodate a growing user base. The startup needs to procure additional cloud computing resources to handle the increased load. It has already determined its requirements for compute instances, memory, storage, and bandwidth. The RFQ requests that IT infrastructure providers submit their best quotes for monthly and yearly pricing options, along with any discounts for long-term commitments. The startup also asks for information about additional services, such as support, monitoring, and security features, that could be included in the quoted price.

An organization may use one or more RFx documents depending on how well it understands the market and requirements. Use an RFI to explore capabilities and narrow options, an RFP to compare solution approaches against defined outcomes, and an RFQ when the requirement is sufficiently standardized for price and commercial terms to drive the selection. The document should use a consistent structure so evaluators can compare vendors fairly.

Due to the technicalities of procurement in IT organizations, solutions architects play an essential role in evaluating vendors' capabilities and approaches from the buyer's perspective and responding to RFP documents from the supplier side. During the RFP process for an IT workload, a solutions architect's expertise is critical. Here is how they might contribute:

1. **Understanding requirements**: The solutions architect begins by thoroughly understanding the project's technical and business requirements, which may include enhancing existing systems, migrating to the cloud, or integrating new technologies.
2. **Designing the solution**: They draft a preliminary IT architecture design that addresses the identified requirements. This includes selecting appropriate technologies, designing the infrastructure layout, and considering integration with existing systems.
3. **Collaborative contribution**: The architect often collaborates with cross-functional teams, including business analysts, project managers, and technical leads, to ensure that the proposal aligns with both business objectives and technical feasibility.
4. **Estimating resources**: They assess the resources required for the project, including hardware, software, cloud services, and personnel hours, ensuring the proposal is both competitive and realistic.
5. **Risk assessment**: Solutions architects identify potential risks in the project and propose mitigation strategies to include in the RFP response.
6. **Documentation**: They help create detailed technical documentation that explains how the proposed solution meets the RFP requirements. This documentation often includes system diagrams, data flow diagrams, and detailed descriptions of the proposed environment.
7. **Pricing strategy**: Solutions architects may work with the finance team to develop a pricing strategy for the proposal, ensuring costs align with the value delivered.
8. **Presentation**: Solutions architects may be part of the team presenting the proposal to the potential client, explaining the technical aspects and answering any technical queries.

A solutions architect tailors a solution to the client's requirements while considering technical viability and cost. For example, if a company is soliciting proposals for a new cloud-based **customer relationship management** (**CRM**) system, the solutions architect first analyzes the existing IT infrastructure and assesses requirements such as scalability and data security.

They would design a cloud solution that integrates with existing systems, such as **enterprise resource planning** (**ERP**) systems, and aligns with marketing strategies. By collaborating with potential vendors, the architect evaluates whether the CRM platforms meet the company's needs and are compatible with its environment. They would also work with legal teams to ensure the solution meets applicable compliance and data management requirements.

A key task is to create a migration strategy to transition data from legacy systems to the new CRM, with minimal business disruption. This also involves estimating the total cost of ownership and considering factors such as subscription costs, customization, data transfer, and training needs. The solutions architect is involved in drafting the technical sections of the RFP response, detailing the proposed architecture, data strategy, and security measures. They would outline the implementation roadmap, addressing how the system will scale over time and what support structure will be in place post-deployment.

The solutions architect also presents and defends the technical strategy to the client's decision-makers, explaining the proposed solution's benefits, constraints, and practical implications. This helps the client assess whether the system can support current needs and adapt as the business grows.

When procuring generative AI or agentic AI capabilities, expand the RFx criteria beyond model quality alone. Ask vendors to explain data use and retention, model and region availability, identity and tenant isolation, tool permission controls, human approval, evaluation methods, audit evidence, portability, pricing units, service limits, incident response, and exit support. A strong proposal should show how the complete application will be governed and operated, not merely provide a benchmark model or demonstration.

## Using generative AI for solution architecture documentation

Generative AI can help you create and maintain a solution architecture document more efficiently, but it should support architecture judgment rather than replace it. You can use an approved AI assistant to summarize requirements, organize workshop notes, compare current and target states, draft diagram descriptions, identify missing sections, and prepare review questions. The architect remains accountable for the facts, decisions, trade-offs, and recommendations in the published SAD.

The quality of the output depends on the quality and authority of the input. Provide approved requirements, architecture standards, decision records, system inventories, policies, and operational evidence. Ask the assistant to cite its sources and identify uncertainty rather than fill gaps with assumptions. Do not send confidential customer data, credentials, regulated records, or proprietary designs to an unapproved model or service.

### AI-assisted SAD workflow

The following diagram shows a governed workflow for using generative AI during SAD development. The workflow begins with approved source material, uses AI to accelerate drafting, and keeps architecture and stakeholder review as formal decision points before publication.

![Figure 17.12 – AI-assisted SAD workflow](assets/fig_17_12.png)

*Figure 17.12 – AI-assisted SAD workflow*

As shown in the preceding diagram, the SAD evolves through a continuous, governed lifecycle. The process begins with approved inputs, including requirements, current architecture, architecture decision records, standards, risks, and supporting evidence. Generative AI can use these inputs to prepare an initial draft, organize traceability, describe diagrams, and identify missing information. The architect then validates the generated content, resolves assumptions, and confirms that the proposed decisions and trade-offs are technically correct. Business, security, delivery, and operations stakeholders review the document before formal approval. The approved SAD is versioned so that decisions, ownership, and changes remain traceable. Feedback from delivery and production operations then becomes an input to the next version.

**Human-in-the-loop governance** remains at the center of this lifecycle because AI assists with documentation but does not own architecture decisions. Architects, subject matter experts, and stakeholders remain accountable for validation and approval. Access control protects sensitive architecture information, source evidence supports factual accuracy, version control records how the design changes, and the audit trail shows who reviewed and approved each decision. This approach helps you use AI to accelerate architecture documentation while preserving human judgment and organizational accountability.

### Documenting generative AI and agentic AI solutions

When the solution itself uses generative AI or agentic AI, the SAD needs additional evidence because behavior is influenced by models, prompts, retrieved context, memory, tools, and policies. Document the deterministic application flow and the probabilistic model behavior separately. This helps reviewers understand which components enforce business rules and which components generate recommendations or plans that require validation.

For a customer support refund agent, for example, the SAD should show the user channel, identity boundary, orchestration workflow, model endpoint, retrieval sources, memory store, tool gateway, refund service, policy checks, approval step, evaluation service, and audit trail. It should also define which actions are read-only, which actions are reversible, and which actions require a human decision. This documentation connects the architecture patterns you learned in *Chapter 8* to the controls used by delivery and operations teams.

For a modernization initiative, the SAD should connect the current architecture to the selected disposition and target design. Record which capabilities are retained, replatformed, refactored, repurchased, or reimagined; how old and new components coexist; which system remains authoritative during transition; and how the team will validate, roll back, and decommission each migration wave.

Use the following checklist to make the AI-related architecture visible in the SAD. The exact depth depends on the business risk, data sensitivity, level of autonomy, and regulatory environment.

| **Documentation area** | **What the SAD should record** | **Why it matters** |
| --- | --- | --- |
| Business goal and autonomy | User goal, success criteria, allowed actions, prohibited actions, risk tiers, and human approval boundaries. | Connects agent behavior to a measurable business outcome and accountable decision owner. |
| Models and instructions | Approved models, routing rules, prompt or instruction versions, structured outputs, and fallback behavior. | Makes behavior changes traceable when models or instructions are updated. |
| Knowledge, context, and memory | Authoritative sources, retrieval filters, freshness, citations, memory types, retention, and deletion rules. | Reduces stale, unauthorized, or excessive context from influencing decisions. |
| Tools, skills, and protocols | Tool and skill catalog, schemas, permissions, MCP or A2A interfaces where used, idempotency, and error handling. | Shows how the agent can affect enterprise systems and where controls are enforced. |
| Evaluation and operations | Evaluation datasets, quality thresholds, traces, cost and latency metrics, incident response, rollback, and ownership. | Provides evidence that the system can be tested, monitored, recovered, and improved. |
| Modernization and transition | Current, transition, and target states; disposition by capability; coexistence boundaries; authoritative systems; migration waves; validation, rollback, and decommissioning criteria. | Connects modernization decisions to controlled delivery and prevents the new design from losing required legacy behavior or carrying forward unnecessary technical debt. |

*Table 17.2 – Documentation checklist for generative AI and agentic AI solutions*

This checklist keeps the SAD focused on the complete system rather than the model alone. It also gives security, engineering, operations, and audit teams a common set of artifacts to review. Store prompts, policies, tool contracts, evaluation datasets, and architecture decision records in version control where possible, and link them from the SAD instead of copying rapidly changing technical detail into one large document.

You should apply the same control principles to AI-generated documentation that you apply to production code. Restrict access to approved repositories, record the model and prompt used for material drafts where required, verify technical claims, review diagrams against the deployed design, and retain the human approver. If the assistant cannot cite an authoritative source, treat the statement as a question for the architect rather than a fact.

Generative AI is most valuable when it reduces administrative work and exposes missing information early. It becomes risky when teams use fluent text as evidence of correctness. A governed workflow lets you gain speed while preserving the ownership, traceability, and review discipline that make the SAD trustworthy.

## Summary

As you learned in this chapter, a solution architecture document gives business and technical stakeholders a shared, traceable view of the solution. You learned how business, logical, process, application, data, integration, infrastructure, security, deployment, and operational views work together to explain the design.

You also learned how to structure the SAD around the solution overview, business context, conceptual design, architecture views, delivery, management, evidence in the appendix, and lifecycle. You compared the traditional SDLC with the AI-DLC and found that AI can generate plans and artifacts, while people retain responsibility for validation and approval. Architecture decision records, version control, ownership, and review gates help keep the document useful as the solution evolves.

Finally, you learned how a solutions architect contributes to RFI, RFP, and RFQ activities and how generative AI can accelerate drafting without replacing human accountability. For generative AI and agentic AI solutions, the SAD should document models, instructions, knowledge sources, memory, tools, autonomy boundaries, approvals, evaluations, and operations. For modernization, it should also connect current, transition, and target states to the selected disposition, validation evidence, rollback approach, and decommissioning plan.

It has been a long journey of learning. You are almost at the end of the book, but before closing, the final chapter will provide some tips for becoming a solutions architect and improving your knowledge.

In the next and final chapter, you will learn various soft skills such as communication styles, ownership, critical thinking, and continuous learning techniques to help you become a better solutions architect.

