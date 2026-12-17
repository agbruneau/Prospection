# Chapter 5: Cloud Migration and Hybrid Cloud Architecture Design

Cloud migration remains one of the most important modernization decisions for enterprise architects. Organizations move to the cloud to improve agility, scale applications faster, reduce infrastructure constraints, strengthen resilience, and create a stronger foundation for data, analytics, and **AI** workloads. At the same time, cloud migration is no longer only about moving servers from a data center to a public cloud. You also need to think about application modernization, security, cost governance, hybrid connectivity, regulatory requirements, and operational readiness.

Many organizations are also refreshing their cloud migration strategies as generative and agentic AI change how teams discover, assess, plan, migrate, and operate workloads. AI-assisted tools can help summarize application documentation, identify dependencies, generate migration runbooks, review code, create test cases, and support CloudOps activities. These tools can reduce manual effort, but they do not replace architectural judgment. You still need to validate recommendations, protect sensitive data, define approval controls, and make migration decisions based on business risk.

Public clouds such as **Amazon Web Services** (**AWS**), Microsoft Azure, Google Cloud, Oracle Cloud, and Alibaba provide a broad set of services for compute, storage, networking, databases, security, analytics, machine learning, and AI. As a solutions architect, you need to understand how to choose the right cloud model, select the right migration strategy, design hybrid connectivity, and operate workloads after migration. In this chapter, you will refresh your cloud thinking and learn how modern cloud migration connects with cloud-native design, hybrid architecture, multi-cloud strategy, CloudOps, and AI-assisted migration.

This chapter covers the following topics:

- Public, private, and hybrid clouds
- Solution architecture in the public cloud
- Creating a cloud migration strategy
- Choosing a cloud migration strategy
- Steps for cloud migration
- Using Generative AI and Agentic AI in cloud migration
- Application optimization in the cloud
- Creating a hybrid cloud architecture
- Taking a multi-cloud approach
- Implementing CloudOps

By the end of this chapter, you will understand the benefits of cloud architecture, common cloud migration strategies, and the major steps required to move workloads safely. You will also learn how hybrid cloud, multi-cloud, CloudOps, and AI-assisted migration can help you design modern cloud solutions with better speed, control, and operational maturity.

## Public, private, and hybrid clouds

Before you plan a cloud migration, you need to understand the **cloud deployment model** that fits your organization. Public, private, and hybrid clouds give you different levels of control, scalability, cost flexibility, and operational responsibility. As a solutions architect, you should choose the model based on workload requirements, data sensitivity, compliance needs, and the business outcomes you want to achieve.

**Public cloud** is a familiar term, but a quick refresher is useful. It is based on a standard computing model in which a service provider makes resources such as **virtual machines** (**VMs**), applications, and storage available to customers over the internet. A public cloud provider such as AWS, Google Cloud, or Microsoft Azure offers on-demand **IT** resources, including servers, databases, networks, and storage, through secure web interfaces or **APIs**. Public cloud services commonly use a pay-as-you-go model, which helps organizations optimize IT resources and reduce idle capacity, thus providing cost benefits.

You can think of the public cloud as an electric power supply model, where you switch on the light and pay only for the amount of electricity you use in units. You stop paying for it from the moment you switch it off. It abstracts you from the complexity of power generation using turbines, facility resource management, and significant infrastructure setup so that you can use the entire service in a simplified way.

In addition to cost benefits, major public cloud providers such as AWS, Microsoft Azure, and Google Cloud help organizations access modern platform capabilities. These capabilities include managed databases, analytics, machine learning, generative AI, containers, serverless computing, observability, and security services. With the public cloud, you can use these capabilities to modernize applications rather than only move infrastructure.

A **private cloud**, or **on-premises cloud**, is owned and accessed by a single organization. Private clouds act as a replication or extension of the company's existing data center. In comparison, a public cloud has a shared tenancy, meaning virtual servers from multiple customers share the same physical server; however, it also offers dedicated physical servers if a customer wants them for licensing or compliance needs.

The third model is a **hybrid cloud**. You use a hybrid cloud when some workloads move to the public cloud while other workloads remain on-premises or in a private environment. This may happen due to legacy dependencies, licensing restrictions, latency requirements, data residency requirements, or compliance obligations. In this situation, the hybrid model helps you connect cloud and on-premises environments so that applications, data, identity, and operations can work together during and after migration.

As multiple public cloud providers continue to mature, many enterprises also consider a multi-cloud strategy. You may use more than one cloud provider to meet resilience, regulatory, vendor management, data, or specialized service requirements. However, multi-cloud also increases operational complexity, so you should choose it for clear business reasons rather than as a default design.

Let's understand more about the public cloud and how it is becoming an essential technology platform for businesses.

## Solution architecture in the public cloud

**Solution architecture** in the cloud has become increasingly important as more enterprises migrate workloads. The public cloud can convert upfront **capital expenditure** into **operational expenditure** and reduce infrastructure constraints. It has also supported the growth of start-ups by allowing them to begin with smaller upfront investments than comparable on-premises environments. This enables organizations to experiment, remain agile, and innovate.

The great thing about cloud computing architecture is that you have an end-to-end view of all components, including the frontend platforms, the application development platform, servers, storage, databases, automation, delivery, and the networks required to manage the entire solution landscape.

Let's learn more about the public cloud architecture.

### Public cloud architecture

A typical definition of the public cloud is a fully virtualized environment accessible over the internet and through a private network. However, public cloud vendors have begun offering on-premises physical infrastructure to facilitate better hybrid cloud adoption. For example, AWS provides Outposts, a fully managed service that extends AWS infrastructure, services, APIs, and tools to customer premises. The public cloud provides a **multi-tenancy model**, where IT infrastructure, such as storage and computational power, is shared among multiple customers; however, it is isolated at the software and logical network levels, so workloads do not interfere with each other. Organizations can create network-level isolation in the public cloud, providing their **virtual private cloud** with the equivalent of a logical data center. Looking at organizations' regulatory needs, the public cloud also provides dedicated physical instances; however, these are accessible over the web.

Public cloud storage achieves high durability and availability through redundancy and replication across multiple data centers. This supports architectural resilience and scalability.

There are three major types of public cloud computing models, as shown in Figure 5.1. On-premises solutions are also shown for comparison purposes.

![Figure 5.1 – Types of cloud computing models](assets/fig_05_01.png)

*Figure 5.1 – Types of cloud computing models*

*Figure 5.1* compares customer responsibilities in an on-premises environment with those in cloud service models. On-premises customers manage the full stack, whereas cloud customers can transfer some responsibilities to the provider. The following points summarize the service models:

- **Infrastructure as a Service** (**IaaS**): Here, a cloud vendor provides infrastructure resources, such as compute servers, networking components, and storage, as managed services. It helps customers use IT resources without worrying about data center overheads, such as heating and cooling, racking and stacking, physical security, and more.
- **Platform as a Service** (**PaaS**): The PaaS model adds a layer of service in which the cloud vendor manages the resources required for your development platform, such as the **operating system** (**OS**), software maintenance and patching, and infrastructure resources. The PaaS model enables your team to focus on writing business logic and handling data by taking care of platform maintenance.
- **Software as a Service** (**SaaS**): The SaaS model adds another layer of abstraction on top of the PaaS and IaaS models, in which the cloud or software vendor provides ready-to-use software, and you pay for the service. Examples include ChatGPT, Claude, Salesforce, ServiceNow, Microsoft 365, and Google Workspace. These services are ready to use, so you do not manage the underlying application or infrastructure.

A fourth model is **function as a service** (**FaaS**), which supports serverless architectures through services such as AWS Lambda. You will learn more about serverless architecture in *Chapter 7*, *Cloud-Native Architecture Design Patterns*. The next section provides a quick overview of the major public cloud providers.

### Popular public cloud providers

A small number of large providers continue to lead the public cloud market, while AI and Agentic AI increasingly shape competition. Synergy Research Group estimated that worldwide cloud infrastructure service revenue reached $419 billion in 2025. In Q4 2025, AWS, Microsoft, and Google held an estimated 28%, 21%, and 14% of that market, respectively, or 63% combined ([https://www.srgresearch.com/articles/genai-helps-drive-quarterly-cloud-revenues-to-119-billion-as-growth-rate-jumped-yet-again-in-q4](https://www.srgresearch.com/articles/genai-helps-drive-quarterly-cloud-revenues-to-119-billion-as-growth-rate-jumped-yet-again-in-q4)).

The providers' results for the quarter ended March 31, 2026, also show strong cloud growth. AWS reported revenue of $37.6 billion, up 28% year over year, while Google Cloud reported $20.0 billion, up 63%. Microsoft's Intelligent Cloud segment reported $34.7 billion, up 28%. These are company-reported business-segment figures, not directly comparable measures of cloud infrastructure market share; Microsoft does not report Azure revenue separately.

([https://www.crn.com/news/cloud/2026/aws-vs-google-cloud-vs-microsoft-azure-q1-earnings-face-off](https://www.crn.com/news/cloud/2026/aws-vs-google-cloud-vs-microsoft-azure-q1-earnings-face-off)).

AWS may be a suitable choice when an organization needs a broad range of managed infrastructure and data services while retaining flexibility in how it builds AI applications. Amazon Bedrock and Amazon Bedrock AgentCore are examples of its model and agent capabilities. The architectural questions are how the workload will connect to existing systems, govern agent actions, meet regional requirements, and control cost.

Microsoft Azure may be a practical choice when an organization already relies heavily on Microsoft identity, productivity, and application platforms. Microsoft Foundry Agent Service provides an option for building and operating agents. The architect should evaluate whether its integration with existing identity, data, security, and hybrid-cloud arrangements meets the workload's needs.

Google Cloud may be a strong candidate when analytics, machine learning, and cloud-native applications are central to the solution. **Gemini Enterprise Agent Platform** provides an option for developing and governing agents. The architect should assess its fit with existing data pipelines, application platforms, access controls, and operating practices.

No provider is the best fit for every workload. Compare the proposed architecture against data location, integration effort, security, resilience, model choice, regional availability, and total cost, rather than selecting a platform solely because it offers agent capabilities.

As a solutions architect, you should not select a cloud provider solely based on market share. You should evaluate the provider's regions, services, pricing model, compliance coverage, AI and data capabilities, agentic AI platform maturity, partner ecosystem, support model, and the skills available in your organization. The AI race gives you more powerful cloud capabilities, but it also increases the need for strong governance, cost control, data protection, model selection, and workload-specific architecture decisions. After understanding the major providers and their strengths, you can start thinking about how to design cloud-native applications.

## Cloud-native architecture

With increasing cloud adoption, cloud-native (or cloud-based) architectures optimize systems for cloud capabilities. A typical on-premises architecture is built around fixed infrastructure, as adding new IT resources, such as servers and computing power, can be time-consuming, costly, and effort-intensive. However, the cloud charges based on usage and provides ease through automation, such as scaling servers up and down on demand, without worrying about a long procurement cycle. Cloud-native architecture focuses on achieving on-demand scale, distributed design, and replacing failed components rather than fixing them.

In cloud-native architecture, you continually build automated operations for recovery, scalability, self-healing, and high availability using cloud capabilities such as **continuous integration** (**CI**), **continuous delivery** (**CD**), and infrastructure automation. This approach encourages continuous optimization for cost and performance as cloud capabilities evolve.

Public cloud providers offer global infrastructure, enabling an application to scale closer to its users. Major providers also offer free-tier services and learning resources that can help you build practical experience. The cloud-native approach enables teams to test ideas without waiting through a long infrastructure-procurement cycle.

With the cloud, customers can avoid provisioning all excess capacity in advance for peak periods such as the holiday shopping season. Elasticity allows resources to scale with demand, which can reduce costs and improve the customer experience.

The cloud enables enterprises to deploy their infrastructure across the globe quickly and access technologies previously unavailable to them. These include access to cutting-edge technologies such as the following:

- Big data and analytics
- Machine learning and AI
- **Internet of Things** (**IoT**)
- Generative AI and agentic AI
- GenAI foundation models

Building a solution architecture for the cloud differs from regular enterprise architecting. When moving to the cloud, you have to develop cloud thinking and understand how to leverage the built-in capabilities. With cloud thinking, you follow the pay-as-you-go model, which means you need to ensure you optimize your workload and run your servers only when required.

> **Note:** In the cloud, the solutions architect must have a holistic view of each component regarding performance, scaling, high availability, disaster recovery, fault tolerance, security, and automation.

Other areas of optimization include cloud-native monitoring and alerting mechanisms. You may not need to migrate your existing third-party monitoring tool from on-premises to the cloud, as you can use native cloud monitoring more effectively and eliminate costly third-party licensing fees. Also, now you can deploy to any part of the world in minutes. Do not restrict yourself to a particular region; use a global deployment model to build better high-availability and disaster-recovery mechanisms.

The cloud offers excellent automation options; you can automate almost everything. Automation reduces errors, shortens time to market, and saves high costs by utilizing human resources more efficiently and freeing them from tedious, repetitive tasks.

The cloud operates on a shared-responsibility model. Cloud providers secure the underlying infrastructure, while customers remain responsible for configuring and protecting their applications and data according to the service model. You should use cloud-native monitoring, alerting, identity, and automation controls to secure the environment.

### Agentic AI architecture in the cloud

As you design cloud-native applications, you also need to consider how the cloud will support generative AI and agentic AI workloads. Traditional cloud-native architecture focuses on scalability, resiliency, automation, **observability**, and service integration. Agentic AI architecture builds on these same principles but adds new design concerns, including model access, context retrieval, tool execution, workflow state, human approval, memory, policy enforcement, and auditability.

As you learned in *Chapter 4*, an agentic AI system should not be designed as a single large prompt directly connected to enterprise systems. You need a clear architecture in which planning, execution, memory, tools, governance, and evaluation have distinct responsibilities. In the cloud, these capabilities are often implemented using managed AI services, vector databases, workflow engines, API gateways, event-driven services, identity controls, monitoring platforms, and policy services.

For example, if you are building an enterprise IT support agent, the cloud architecture may include a chat interface, an agent runtime, a retrieval layer connected to runbooks and incident history, a tool gateway connected to monitoring and ticketing systems, and an approval workflow for high-risk remediation actions. This makes the system easier to secure, test, observe, and improve over time.

In this chapter, you only need to understand where agentic AI fits into cloud architecture. In *Chapter 8*, *Agentic AI Application Design Patterns*, you will learn detailed architectural patterns for building agentic AI systems using cloud platforms and open-source technologies. You will also see how to design practical solutions using model gateways, orchestration frameworks, vector stores, workflow engines, evaluation services, and governance controls.

Let's continue with designing cloud-native architecture, as it provides the foundation you need to run modern applications effectively. This foundation is important whether your application uses microservices, event-driven architecture, domain-driven design, or agentic AI. When you build this foundation well, you can scale services, integrate systems, automate operations, secure workloads, and support new AI-driven capabilities with greater confidence.

### Designing cloud-native architecture

Each organization may have a different opinion on cloud-native architecture, but at its core, becoming cloud-native is about leveraging all cloud capabilities as effectively as possible. True cloud-native architecture is about designing your application from the ground up to run in the cloud.

Cloud-native does not mean hosting your application on the cloud platform; it is about leveraging services and features provided by the cloud. This may include the following:

- Containerizing your monolithic architecture in a microservice and creating a **CI/CD** pipeline for automated deployment
- Building a serverless application with services such as AWS Lambda and Amazon DynamoDB, a managed NoSQL database
- Creating a serverless data lake by using Amazon S3, a managed object-storage service; AWS Glue for **extract, transform, and load** (**ETL**) workloads; and Amazon Athena for ad hoc queries
- Building generative AI and agentic AI applications by using managed AI services such as Amazon Bedrock for model access, agents, and retrieval-augmented generation
- Using Amazon SageMaker AI for model training, fine-tuning, deployment, evaluation, and **machine learning operations** (**MLOps**)
- Using a cloud-native monitoring and logging service, such as Amazon **CloudWatch**
- Using a cloud-native auditing service, such as AWS **CloudTrail**

The following diagram is an example of a cloud-native serverless architecture for a micro-blogging application:

![Figure 5.2 – Cloud-native micro-blogging application architecture](assets/fig_05_02.png)

*Figure 5.2 – Cloud-native micro-blogging application architecture*

*Figure 5.2* shows a cloud-native micro-blogging architecture built with serverless services on AWS. Amazon Route 53 manages **Domain Name System** (**DNS**) routing and sends user requests to Amazon API Gateway, which provides a secure entry point for the application APIs. AWS Lambda runs the application logic for user validation, user profile lookup, and blog post processing. Amazon DynamoDB stores user profile data, post metadata, and application state, while Amazon S3 stores blog assets such as images, videos, and static content.

As users create or view posts, Lambda functions validate the user, check profile and subscription information in DynamoDB, and retrieve required assets from Amazon S3. Because these services are managed and serverless, you can scale the application without provisioning or managing servers. This makes the architecture suitable for a micro-blogging platform, where traffic can change quickly in response to user activity, campaigns, or viral content.

This architecture also adds an asynchronous AI enrichment path. After a post is created, the application publishes an event through Amazon EventBridge or Amazon **Simple Queue Service** (**SQS**). An AI enrichment Lambda function can then call Amazon Bedrock to moderate content, generate summaries, extract tags, create embeddings, or support retrieval-augmented generation. The enriched metadata can be stored in DynamoDB and indexed for vector search, helping the application deliver better search results and personalized feeds.

This design keeps the main user request path simple and fast, while AI processing runs in the background. As a solutions architect, you should follow this pattern when AI processing may add latency, cost, or risk to the core transaction. You also need to monitor both paths using services such as Amazon CloudWatch and AWS CloudTrail and apply AWS **Identity and Access Management** (**IAM**) controls so that performance, security, auditability, and cost remain manageable as the application grows.

These managed cloud services handle important aspects of availability, recovery, and scalability so that you can focus on feature development. Instead of paying for continuously running application servers, you generally pay for requests, processing, and stored data according to each service's pricing model.

The benefit of cloud-native architecture is that it enables fast-paced innovation and team agility. It simplifies building out a complex application and infrastructure. As you focus strictly on designing and building your networks, servers, file storage, and other computing resources, you can leave the physical implementation to your cloud computing provider.

There are many more examples in the areas of storage, networking, and automation for building cloud-native architecture. You will learn more about this architecture in *Chapter 7*, *Cloud-Native Architecture Design Patterns*.

Throughout this book, you will learn about the cloud perspective of solution architecture and get an in-depth understanding of cloud architecture. In the next section, you will learn about various strategies for cloud migration.

## Creating a cloud migration strategy

Your cloud strategy helps you determine the right migration approach and prioritize applications based on business value, risk, cost, and technical readiness. In many organizations, cloud migration is no longer driven only by data center constraints or infrastructure cost. It is also driven by the need to modernize applications, stay competitive, launch new features faster, and improve the customer experience with technologies such as generative AI, agentic AI, advanced analytics, machine learning, and IoT. As a solutions architect, you should connect each migration driver to a clear business outcome, such as faster product delivery, greater resilience, reduced operational effort, improved scalability, or stronger innovation capability.

These are some of the reasons that can trigger an initiative for cloud migration and hybrid cloud strategies:

- Data center constraints, such as aging infrastructure, lease expiration, limited storage, limited compute capacity, or the need for a technology refresh.
- Application modernization needs, including improved scalability, reliability, and maintainability; faster deployment; and support for cloud-native patterns such as containers, serverless, microservices, and event-driven architecture.
- Business innovation needs include launching new digital features more quickly, improving the customer experience, and adopting technologies such as generative AI, agentic AI, advanced analytics, machine learning, intelligent search, personalization, and IoT.
- Cost and operating model improvements, such as reducing upfront capital expenditure, optimizing IT resources, lowering maintenance effort, and moving toward a consumption-based cost model.
- Resilience and global reach requirements, such as improving disaster recovery, business continuity, operational resilience, and content delivery through CDN and edge services.
- Workforce productivity and business agility goals, such as using automation, self-service platforms, AI-assisted operations, and repeatable delivery pipelines to improve engineering and operations efficiency.

Every organization has a different strategy, and a one-size-fits-all approach does not work for cloud adoption. The most common use cases are deploying development and testing environments in the cloud to give developers greater agility and help them move faster. As hosting web applications is becoming more economical and straightforward with the cloud, organizations are using it for digital transformation by hosting their websites and digital properties in the cloud.

For application accessibility, it is essential not only to build an application for the web browser but also to ensure it is accessible on smartphones and tablets. The cloud helps with this transformation by providing scalable backend services, global content delivery, identity services, APIs, and mobile integration capabilities. Data processing and analytics are also major areas where enterprises use the cloud, as it is faster and more cost-effective to collect, store, analyze, and share data at scale.

The cloud also makes it easier to add modern AI capabilities to applications. You can use generative AI to create summaries, recommendations, product descriptions, support responses, and personalized content. You can also use agentic AI to automate multi-step tasks, such as customer onboarding, incident triage, claims processing, and workflow assistance, while maintaining human approval and governance controls. Use them only when a defined workflow justifies the added data, security, reliability, evaluation, and cost requirements. For example, a retailer does not need an agent to process a return that clearly meets a 30-day policy. A rules-based service can check the purchase date and order status. A disputed return may justify AI assistance if staff must review customer messages, warranty terms, and delivery records across several systems. An agent could gather and summarize that evidence, then route a recommendation to a person for approval. The final refund decision and payment should remain subject to the retailer's policy and authorization controls.

Cloud adoption is not just about choosing the platform, security design, and operations; you also need to consider people, processes, and culture. For cloud migration success, you must align leaders and earn team commitment through upskilling. You need to define the vision across the organization to ensure a successful cloud transition.

Often, migration projects adopt multiple strategies and utilize different tools accordingly. The migration strategy will influence the migration time and how applications are grouped for migration. The following diagram shows some of the commonly used strategies for migrating existing applications to the cloud:

![Figure 5.3 – Cloud migration strategy](assets/fig_05_03.png)

*Figure 5.3 – Cloud migration strategy*

As shown in *Figure 5.3*, application discovery is the starting point for choosing the right migration or modernization path. During discovery, you identify application dependencies, data flows, infrastructure requirements, business criticality, compliance needs, and operational risks. This helps you decide whether an application should be retired, retained, relocated, rehosted, replatformed, refactored, repurchased, or rebuilt using a cloud-native approach.

For applications that need to move quickly with minimal change, you can use migration options such as relocate, rehost, or replatform. Relocate moves an application platform to the cloud with limited application-level change. Rehost, often called lift-and-shift, moves workloads to cloud infrastructure with minimal modification. Replatform makes targeted changes so the application can use selected managed services, such as managed databases, load balancing, monitoring, or container platforms. These approaches are useful when speed, data center exit, or operational continuity is the main priority.

For applications that need better scalability, agility, and long-term maintainability, you can use modernization options such as cloud-native redesign, refactoring, reimagining, or repurchasing. A cloud-native approach helps you use managed services, automation, event-driven patterns, containers, serverless computing, and observability from the beginning. Refactoring goes deeper by redesigning application services, data models, and integration patterns while keeping the core business capability largely unchanged. Reimagining goes beyond application architecture and asks whether the business process, user experience, workflow, data usage, and AI capabilities should be redesigned to achieve better outcomes. Repurchasing replaces an existing application with a SaaS or managed product, such as replacing an older **customer relationship management (CRM)** system with a cloud-based CRM platform.

Not every application should be migrated. If an application has low business value, duplicate functionality, or high migration risk with limited benefit, you may choose to retire it. If the application must stay in the current environment for regulatory, latency, licensing, or dependency reasons, you may retain it and integrate it with the cloud through a **hybrid architecture**. These decisions are as important as migration decisions because they prevent unnecessary cost and complexity.

An organization usually uses a mix of migration strategies. For example, if the operating system for an application is reaching the end of life, you may use the migration program as an opportunity to replatform the workload to a supported OS version and validate it in the cloud. If you want to replace an old CRM solution, you may choose a repurchase strategy and move to a SaaS platform. If you want to improve release speed and business agility, you may refactor a monolithic application into smaller services. Your business objectives should drive these choices. When cost efficiency and speed are the primary drivers, rehosting or replatforming may be suitable. When innovation, agility, and user experience are the main goals, cloud-native modernization and refactoring become more important.

### Lift and shift migration

Lift-and-shift is the fastest migration mode; it requires minimal work to move your application. However, this mode does not fully leverage cloud-native features at the beginning. Let's look at the most common migration strategies (**rehost**, **replatform**, and **relocate**) often used for lift-and-shift.

#### Rehost

Rehosting is fast, predictable, repeatable, and economical, which makes it the preferred method for migrating to the cloud. Rehosting is one of the quickest cloud migration strategies, in which the server or application is lifted and shifted from the source on-premises environment to the cloud. Minimal changes may be made to the resources during the migration process.

Customers often use rehosting to migrate their applications to the cloud quickly, then focus on optimization once the applications run there. This technique allows them to realize the cost benefits of using the cloud.

Customers typically use the rehosting technique for the following:

- A temporary development and testing environment
- When servers are running packaged software, such as SAP and Microsoft SharePoint
- When an application does not have an active roadmap

While rehosting is intended for packaged software and helps you move quickly into the cloud, you may need to upgrade underlying application platforms, such as operating systems. In such a situation, you can use the replatform approach of cloud migration.

#### Replatform

When an operating system, server platform, or database version reaches the end of support, it can trigger a cloud migration project. For example, you may upgrade a Windows-based workload from Windows Server 2016 to Windows Server 2025, or modernize a database platform by moving to Oracle Database 23ai or a managed cloud database service. In this strategy, you upgrade the underlying platform as part of the migration without changing the core application architecture. This allows you to reduce support risk, improve security posture, and move to a more current operating model while keeping the application design largely unchanged.

When using the replatform migration strategy, you may need to reinstall your application on the target environment, which triggers application changes. This requires thorough testing of your application after replatforming to ensure and validate its post-migration operational efficiency.

The following common reasons warrant the use of the replatform technique:

- Changing or upgrading the OS
- Changing or upgrading the database engine
- Updating to the latest release of the application package
- To get the benefits of managed services that are available from cloud vendors, such as managed storage, databases, application deployment, and monitoring tools

Replatforming helps you upgrade your application's underlying platform as you migrate to the cloud. You can migrate your application to the cloud if it is deployed in containers or on VMware. Now, let's learn more about the relocation strategy.

#### Relocate

You may deploy your application using containers or VMware appliances in your on-premises data center. You can move such workloads to the cloud using the accelerated migration strategy: **relocate**. Relocation helps you move hundreds of applications in days. You can quickly relocate applications based on VMware and container technologies to the cloud with minimal effort and complexity.

The relocation strategy requires only a small upfront developer investment or a test schedule, since it provides the agility and automation you expect from the cloud. You need to determine existing configurations and use VMware vMotion or Docker to relocate your servers to the cloud. You will learn more about Docker in *Chapter 9*, *Performance Considerations*.

> **Note:** **vMotion** is known for live migration. It is a VMware technology that enables a virtual instance to be moved from one physical host server to another without any interruption to the service.

While migrating your application to the cloud, you may want to take the opportunity to rebuild and re-architect it to make it more cloud-native. The cloud-native approach allows you to use the full capabilities of the cloud. Let's learn more about the cloud-native approach.

### The cloud-native approach

When your team decides to move to a cloud-native approach, in the short term, it seems like more upfront work and a slower migration to the cloud. This is a bit costly, but it pays off in the long term when you leverage cloud benefits with an agile team to innovate.

With a cloud-native approach, you will see a drastic decrease in costs over time, as you can optimize your workload for the right price while maintaining performance with the pay-as-you-go model. The cloud-native approach includes containerizing your application by rearchitecting it as microservices or adopting a purely serverless approach.

Let's learn more about the refactor and repurchase methods for the cloud-native migration approach.

#### Refactor

The refactor method involves changing the application's architecture or code to improve its performance in the cloud. In this pattern, you usually keep the same business capability, but you improve how the application is built, deployed, scaled, secured, and operated. For example, you may break a monolithic application into smaller services, move state out of the application server, replace custom middleware with managed services, containerize application components, or redesign parts of the data layer.

Refactoring is useful when the existing application still has business value, but its architecture limits scalability, release speed, resilience, or maintainability. For example, an e-commerce company may refactor its order-processing system by separating the catalog, cart, payment, and fulfillment functions into independent services. This allows different teams to update and scale each function without deploying the entire application. In a banking system, you may refactor only the customer notification module to use an event-driven pattern while keeping the core transaction system largely unchanged.

Common examples of refactoring include changing the runtime platform, moving from traditional databases to cloud-managed databases, replacing middleware products, decomposing a monolith into microservices, containerizing application components, adopting serverless functions for selected workflows, recoding high-risk components, and modernizing a data warehouse to support analytics and customer insight.

Refactoring provides benefits such as improved scalability, faster deployment, stronger fault isolation, and better use of cloud-native services. However, it requires more engineering effort than rehosting or replatforming. You need to consider application dependencies, team skills, testing effort, data consistency, network communication, security, compliance, and operational maturity. A full microservices redesign may not be required for every application. In many cases, you can start with selective refactoring, modernizing the components that cause the most business or operational pain.

Refactoring helps you modernize the existing application so that it can run more effectively in the cloud. However, once you start changing the architecture, you may also find opportunities to improve the business process itself. This is where the discussion moves from refactoring the application to reimagining the capability. Instead of only asking how to make the current system more scalable or maintainable, you begin by asking whether the user experience, workflow, automation model, and data usage should be redesigned to achieve a better business outcome.

#### Reimagine

The reimagine pattern goes beyond improving the existing application architecture. In this pattern, you rethink the business capability, user experience, workflow, data usage, and automation model. You are not only asking how to move the application to the cloud. You are asking whether the business process should work differently with cloud-native services, generative AI, agentic AI, analytics, automation, and modern integration patterns.

For example, instead of only refactoring a legacy customer support portal, you may reimagine the support experience as an AI-assisted service platform. The new design may include a generative AI assistant for customer self-service, an agentic AI workflow for case triage, retrieval from approved knowledge articles, sentiment analysis, automated routing, and human approval for refunds or sensitive actions. In healthcare, instead of only modernizing a prior authorization application, you may reimagine the process with document intelligence, clinical policy checks, workflow orchestration, and guided human review.

Common examples of reimagining include replacing manual workflows with intelligent automation, adding generative AI copilots, using agentic AI for multi-step business processes, creating personalized digital experiences, redesigning analytics-driven decision workflows, building event-driven customer journeys, and replacing fragmented legacy systems with a new cloud-native product experience.

Reimagining can create stronger business value than refactoring, but it also requires broader alignment. You need product owners, business stakeholders, security teams, compliance teams, operations teams, and end users involved early. The main risks are scope growth, unclear ownership, weak governance, and overuse of new technology without a clear business outcome. As a solutions architect, you should use reimagine when the goal is not only technical modernization but also a better customer experience, faster business processes, new digital capabilities, or an improved operating model.

Sometimes, a significant effort is made to rebuild an application. As an architect, you should evaluate whether purchasing a SaaS product will yield a better **return on investment** (**ROI**). Let's explore the repurchase strategy in more detail.

#### Repurchase

When your IT resources and projects are migrated to the cloud, you may need servers or applications that require you to purchase a cloud-compatible license or release. For example, the current on-premises license for your application may need to be validated when you run it in the cloud.

There are multiple ways to address such licensing scenarios. You can purchase a new license and continue using your application in the cloud, or drop the existing one and replace it with another one in the cloud. This replacement could be a SaaS offering of the same application.

The cloud may not be the answer to all of your problems, and sometimes, you will find a legacy application that may not benefit from cloud migration or discover rarely used applications that can be retired.

> **Note:** **Workload rationalization**
>
> Workload rationalization is a strategic process in cloud migration and architecture design, focusing on consolidating similar services to streamline operations and enhance efficiency. This approach involves evaluating and amalgamating disparate systems, such as multiple CRM systems, into a unified solution. The goal is to eliminate redundancy, reduce complexity, and optimize resource utilization across the organization's IT landscape.
>
> In many firms, workload rationalization is a critical initiative that guides decisions about which applications to keep, update, retire, or consolidate. This process not only simplifies the technological stack but also aligns IT resources with business objectives, ensuring that each service is necessary, efficient, and contributes to the organization's overarching goals. Through rationalization, companies can achieve a more agile, cost-effective, and scalable IT infrastructure, which is particularly beneficial in the context of cloud migration and hybrid cloud architectures, where efficiency and adaptability are key.

Let's learn about the retain or retire strategy in more detail next.

### Retain or retire

When planning a cloud migration, it may be necessary to move only some applications. You may need to retain some applications due to technology constraints; for instance, legacy applications coupled with on-premises servers that cannot be moved. On the other hand, you may retire some applications and use cloud-native capabilities, for example, third-party application monitoring and alerting systems. Let's learn more about the retain or retire strategy.

#### Retain

You might encounter a few applications in your on-premises environment that are essential to your business but unsuitable for migration due to technical reasons, such as the OS/application not being supported on a cloud platform. In such situations, your application cannot be migrated to the cloud, but you can continue running it in your on-premises environment.

For such servers and applications, you may need to perform only an initial analysis to determine their suitability for cloud migration. However, the server or application may still have dependencies on migrated applications. Therefore, you may need to maintain connectivity between these on-premises servers and your cloud environment. In the *Creating a hybrid cloud architecture* section of this chapter, you will learn more about on-premises-to-cloud connectivity.

You may want to retain complex legacy systems on-premises and prioritize them for later migration; however, during discovery, organizations often find applications that are not in use but still occupy infrastructure space. You can choose to retire such applications. Let's explore more about the retirement strategy.

#### Retire

While migrating to the cloud, you may discover the following:

- Rarely used applications
- Applications consuming an excessive amount of server capacity
- Applications that may not be required due to cloud incompatibility

In such a situation, you can retire the existing workload and take a more cloud-native approach.

A retirement strategy can be applied to hosts and applications that will soon be decommissioned. This also applies to unnecessary and redundant hosted applications. Depending on your business needs, such applications can be decommissioned on-premises without migrating to the cloud. Hosts and applications that are commonly suited for retirement include the following:

- On-premises servers and storage for disaster recovery purposes
- Server consolidation to resolve redundancies
- Duplicate resources due to mergers and acquisitions
- Alternative hosts in a typical high-availability setup
- Third-party licensed tools (such as workload monitoring and automation) that are available as built-in capabilities in the cloud

Most migration projects employ multiple strategies, and different tools are available for each strategy. The migration strategy will influence the migration time and how applications are grouped for migration. Cloud migration is a good time to review your overall inventory and eliminate any ghost servers that have gone unaccounted for. In this section, you learned about various cloud strategies. Let's take a quick look at comparing them in the next section.

## Choosing a cloud migration strategy

Choosing the right migration strategy for cloud adoption that aligns with your business drivers is critical. Consider various constraints such as financial, resources, time, and skills. You can compare the effort required for the different strategies covered in the previous section in the following table. The bars in the table depict the amount of time and cost required for each strategy and the level of the optimization opportunity.

| **Migration strategy** | **Description** | **Time and cost** | **Optimization opportunities** |
| --- | --- | --- | --- |
| **Retire or retain** | Remove low-value systems or keep workloads in place when migration value is limited. | Low | Portfolio simplification |
| **Relocate** | Move an application platform to the cloud with minimal application-level change. | Low to medium | Post-migration optimization |
| **Rehost** | Lift and shift workloads to cloud infrastructure with limited modification. | Low to medium | Post-migration optimization |
| **Replatform** | Make targeted changes so the application can use selected managed cloud services. | Medium | Managed service adoption |
| **Refactor** | Redesign application services, data models, and integration patterns for cloud-native use. | High | Cloud-native scalability |
| **Reimagine** | Redesign the business capability, user experience, workflow, and AI-enabled operating model. | Very high | New digital capability |
| **Repurchase** | Replace an existing application with a SaaS product or managed cloud solution. | Medium | Managed service adoption |

*Table 5.1 – Comparison of cloud migration strategies*

As shown in the preceding table, each migration strategy offers a different balance of time, cost, technical change, and optimization opportunities. Retire or retain helps you simplify the portfolio or avoid unnecessary migration when business value is low. Relocate and rehost are usually faster options because they require limited application changes, but they offer fewer cloud optimization benefits initially. Replatform offers a middle path by allowing the selective use of managed cloud services without a full redesign. Refactoring requires more effort because you redesign services, data models, and integration patterns, but it can improve scalability, agility, and long-term maintainability. Reimagine goes even further by redesigning the business capability, user experience, workflow, and AI-enabled operating model, creating the greatest opportunity for new digital value. Repurchase is useful when a SaaS or managed product can meet the business need better than continuing to modernize an existing application.

Cloud migration, while offering numerous benefits such as scalability, flexibility, and cost-efficiency, also comes with its own set of risks. Organizations must be aware of these potential pitfalls to mitigate them effectively. Possible risks include:

- **Data loss and leakage**: During migration, sensitive data is at risk if not properly encrypted and managed. Ensuring data integrity and security during the migration process is crucial to preventing data breaches.
- **Downtime**: Migration can cause system downtime, disrupting business operations. Planning and executing the migration in phases or during off-peak hours can minimize the impact on business continuity.
- **Cost overruns**: Without proper planning and an understanding of cloud pricing models, organizations can incur unexpected costs. It is essential to have a clear roadmap and budget for the migration process.
- **Performance issues**: Applications may not perform as expected in the cloud due to architectural differences or unforeseen compatibility issues. Rigorous testing and optimization are necessary post-migration.
- **Skill gaps**: The lack of expertise in cloud computing within the organization can hinder the migration process and future operations. Investing in training and possibly hiring specialists can mitigate this risk.
- **Interoperability and integration challenges**: Ensuring that existing systems and applications work seamlessly with cloud services can be complex, requiring robust integration and testing strategies.
- **Compliance**: Adhering to industry regulations and standards can be challenging in cloud environments, especially for organizations operating in highly regulated sectors.
- **Vendor lock-in**: Relying too heavily on a single cloud provider's technologies and services can make switching providers difficult in the future, potentially reducing flexibility and cost-efficiency.

To reduce the risks associated with cloud migration, it is always recommended to take a phased approach. First, prioritize business functionality and optimize applications to realize cost savings, performance improvements, and greater resource productivity. Try to migrate first; then, in subsequent phases, you can go for optimization. For example, if you are migrating an application that uses a Microsoft SQL Server database and replacing it with a cloud-native database such as Amazon Aurora or Azure SQL, the best approach is to migrate the application in the first phase, followed by migrating the database while monitoring risk and application stability in the second phase. You can optimize your application in subsequent steps by using a cloud-native serverless tech stack, including AWS Lambda, Amazon API Gateway, and Amazon DynamoDB.

The migration strategy should be defined to enable quick execution by allowing teams to work independently. The cloud migration strategy can affect other organizational factors, such as whether to build engineering functions in-house or outsource. Migrating to the cloud also offers an excellent opportunity to adopt or enhance a DevOps culture within the organization. This culture emphasizes collaboration between development and operations teams, streamlining workflows, and boosting efficiency.

> **Note:** Organizations often see the unexpected advantage of optimizing the workload and tightening security while running application discovery to prepare for migration.

There are multiple phases involved in cloud migration. In the next section, you will learn about the steps for cloud migration.

## Steps for cloud migration

In the previous section, you learned about different migration strategies, and you may have started to group your applications to apply the appropriate migration technique. These strategies are also known as the **7 Rs** (retain, retire, relocate, rehost, repurchase, replatform, and refactor/reimagine), and some or all of them could be part of your cloud journey.

Because you may need to migrate and manage multiple applications in the cloud, establish a cloud **Center of Excellence** (**CoE**) and standardize the process through a cloud migration factory. The cloud CoE includes experienced people from IT and business teams who form a dedicated cloud team and help build cloud expertise across the organization. The cloud migration factory defines migration processes, tools, and the steps shown in *Figure 5.4*.

![Figure 5.4 – Cloud migration steps](assets/fig_05_04.png)

*Figure 5.4 – Cloud migration steps*

*Figure 5.4* summarizes the following cloud migration steps:

- **Discover**: Discovery of cloud migration portfolios and on-premises workloads
- **Analyze**: Analyze discovered data and workloads
- **Plan**: Plan the migration to the cloud and define the migration strategy
- **Design**: Design the application as per the migration strategy
- **Migrate**: Execute the migration strategy
- **Integrate**: Integrate with other applications and system dependencies
- **Validate**: Validate functionality after migration
- **Operate**: Plan to operate in the cloud
- **Optimize**: Optimize your workload for the cloud

One of the initial steps of a cloud migration project is to assess and prioritize the applications for migration. To accomplish this, you need to get a complete inventory of the IT assets in your environment to determine which servers, applications, and business units are suitable for migrating to the cloud, prioritize the migration plan, and determine a migration strategy for these applications. Let's drill down into each step and learn more about it.

### Discovering your portfolio and workloads

In the discovery phase of your migration project, you identify and capture detailed data about your cloud migration portfolio, including the scope. You identify servers and applications in your portfolio, along with their interdependencies and current baseline performance metrics. In addition, workload discovery includes understanding the following components:

- **Storage**: Identifying the amount and type of data stored, such as databases and files. For example, discovering whether an application uses 1 TB of block storage for database operations.
- **Networking configurations**: Understanding network topology, including subnets, firewalls, and load balancers. For instance, identifying that an application spans multiple subnets with specific firewall rules.
- **Security and compliance needs**: Documenting security policies, data protection mechanisms, and compliance requirements, such as identifying that an application must comply with **GDPR** and use encryption for data at rest.
- **Application release frequency**: Knowing how often new releases are deployed, such as determining whether an application follows a bi-weekly release schedule.
- **DevOps model**: Understanding the integration and deployment processes, tools used, and automation level. For example, the organization uses **Jenkins** for CI/CD with a high degree of pipeline automation.
- **Escalation path**: Documenting the process for handling incidents and outages, such as identifying key contacts and procedures in case of a service disruption.
- **OS maintenance and patching**: Understanding how and when OS updates are applied, such as whether servers are auto-patched monthly or manually updated.
- **Licensing requirements**: Identifying any software licenses that need to be maintained or updated, such as checking whether the application uses licensed middleware that needs to be accounted for in the cloud.
- **Other associated assets**: Noting additional components tied to the workload, such as external dependencies, third-party services, or integrated tools. For example, recognizing an application's dependency on an external payment gateway service.

In addition to helping you design and architect the target cloud environment and estimate costs, detailed discovery can also help identify issues in the application's current state that may require mitigation before you migrate to the cloud.

Portfolio discovery identifies all the IT assets involved in your cloud migration project, including servers and applications, their dependencies, and performance metrics.

You will also need to gather business details about your resources, such as the current state of the resource, the application's refresh cycle, the application's roadmap, and the business criticality of the server or application. These details will help you determine your migration strategy and create a migration plan. In most organizations, these details are maintained across multiple business units and teams. Therefore, during the discovery process, you may have to interact with various teams, such as business, development, data center, network, and finance.

It is essential to understand that your discovery landscape will depend on various factors:

- What has already been migrated to the cloud?
- What application dependencies are there, along with resources and assets?
- What are the business drivers for cloud migration?
- What is the estimated duration for the entire migration project?
- How many phases will the migration process have?

One of the top challenges of a migration project is determining interdependencies among applications, particularly since they pertain to **input/output** (**I/O**) operations and communications. Cloud migration becomes even more challenging as organizations expand due to mergers, acquisitions, and growth. Organizations often do not have complete information about the following:

- The inventory of the number of servers
- Server specifications such as the type and version of OS, RAM, CPU, and disk
- Server utilization and performance metrics
- Server dependencies
- Overall networking details

Performing thorough portfolio discovery helps in answering questions such as the following:

- Which applications, business units, and data centers are good candidates for migration?
- How suitable are the applications for migrating to the cloud?
- What are known or possible unknown risks associated with migrating an application to the cloud?
- How should the applications be prioritized for migration?
- Which other IT assets is the application dependent on?
- What are the best migration strategies for the application?
- Is it better to have some downtime for the application than to perform a live migration, given its dependencies and risks?

Discovery tools vary by deployment method, operating model, support, and the evidence they collect. The main approaches are as follows:

- **Agent-based solutions** require a software client to be installed on servers or endpoints to gather detailed information. For example, you may install a monitoring agent across the environment to collect performance metrics, software inventory, process information, system logs, and dependency data. This approach can provide deep visibility, but it also requires installation, permissions, rollout planning, and ongoing maintenance.
- **Agentless solutions** capture discovery information without installing additional software on each server. For example, you may use network-based scanning tools or cloud migration assessment tools that connect through existing protocols, management interfaces, logs, or APIs to identify open ports, running services, infrastructure dependencies, and security risks. This approach is usually faster to start, but it may provide less detail than agent-based discovery.
- **AI-assisted and agentic AI-based solutions** use generative AI, automation, and governed agent workflows to help analyze discovery results and accelerate migration planning. For example, an agentic AI solution can review application inventory, performance data, dependency maps, known incidents, **configuration management database** (**CMDB**) records, and architecture documents to suggest migration groups, identify missing information, draft migration runbooks, and recommend validation checks. You should treat these outputs as decision support, not automatic approval. Human architects, application owners, security teams, and operations teams still need to validate the recommendations before finalizing migration decisions.

Some solutions perform port scanning to probe a server or host for open ports. In contrast, others perform packet scanning, often involving capturing and analyzing network packets to decode the information. The tools also vary based on the granularity of the discovered data, the storage types, and the reporting options. For example, some tools can provide a higher level of intelligence beyond the network and can also determine the type of applications that are running.

The complexity of the discovery process depends on the organization's workload and whether it already has a well-maintained inventory. Discovery processes are typically run for at least a couple of weeks to gather more holistic information about your environment. Once you discover all the necessary information, you need to analyze it. Let's look at the analysis step in more detail.

### Analyzing the information

Analyzing information is crucial for cloud migration, as it provides a detailed understanding of the current IT landscape and enables informed decision-making. This analysis helps identify which applications and workloads are suitable for migration, assess their compatibility with cloud environments, and determine the optimal cloud services and architecture. It also uncovers dependencies between applications and infrastructure, ensuring a smooth transition without disrupting business operations. Moreover, a thorough analysis helps anticipate and mitigate potential risks, optimize resource allocation, and forecast costs, thereby ensuring a cost-effective and successful cloud migration.

To identify server and application dependencies, you need to analyze network connectivity data, port connections, and system and process information on the hosts. Depending on your tool, you can visualize all the connections on a server to identify its dependencies, or run queries to list all the servers running a specific process, using a particular port, or communicating with a specific host.

To group your servers and applications for migration scheduling, identify patterns in your host configurations. Often, prefixes are embedded in server hostnames to indicate their association with a particular workload, business unit, application, or requirement. Some environments also use tags and other metadata to associate such details with the host.

To right-size your target environment, you can analyze the **performance metrics** for your servers and applications:

- If a server is *over-provisioned*, you can revise your right-size mapping information. You can also optimize this process by using utilization data for the server/application rather than the server specifications.
- If a server is *under-provisioned*, you might assign it a higher priority for cloud migration.

You can combine the insights you gain with your resource availability and business requirements to prioritize your cloud migration workload. This can help you determine how many servers are included in each cloud migration sprint.

Based on the discovery and analysis of your cloud migration portfolio, you can determine an appropriate strategy for migrating your applications to the cloud. For instance, servers and applications that are less complex and run on a supported OS might be suitable candidates for a lift-and-shift strategy. Servers or applications running on an unsupported OS may require further analysis to determine an appropriate strategy.

The next phase in your migration project is *planning cloud migration*. In this phase, you will use the information you gathered during the portfolio discovery phase and analysis to create an efficient migration plan. Let's look at migration planning in more detail.

### Creating a migration plan

In a cloud migration project, discovery, analysis, and planning are tightly integrated. You fully discover your cloud migration portfolio and analyze the data to create a migration plan. By the end of the analysis phase, based on your analysis and the details you have gathered from business owners, you should be able to do the following for each server/application that is part of your cloud migration portfolio:

- **Choose a migration strategy**, depending on your organization's cloud adoption strategy. You may be limited to specific choices within the retain, retire, relocate, repurchase, rehost, re-platform, and refactor strategies.
- **Assign a priority** for migrating the resources to the cloud. Eventually, all resources in the cloud migration portfolio may migrate to the cloud, but this priority will determine the migration's urgency. A higher-priority resource might move earlier in the migration schedule.
- **Document the business driver** for migrating resources to the cloud, which will drive the need and priority for the migration.

Planning uses the information collected during the discovery and analysis phases to create **migration waves**. Waves are logical groupings of resources that can be deployed sequentially to production and test/dev environments during cloud migration. By the end of this phase in your migration project, you should be able to create an ordered backlog of applications that can migrate to the cloud.

In addition to choosing a migration strategy, the main goals of the migration planning phase include the following:

- Defining the success criteria for the migration
- Determining the right size of the resources in the cloud
- Determining the priority of applications to migrate to the cloud
- Identifying migration patterns
- Creating a detailed migration plan, checklist, and schedule
- Creating migration sprint teams
- Identifying tools for migration

> **Note:** Sprints and backlogs are part of the continuous delivery methodologies Agile and Scrum.

In preparation for the migration planning phase, you need to have conducted a detailed discovery and analysis of all the IT assets in your cloud migration portfolio. Migration planning includes determining the cloud account structure and designing the network topology for your application. It is also essential to understand hybrid connectivity with the target cloud environment. Hybrid connectivity will help you plan for applications that depend on resources that are still running on-premises.

The order of application migration can be determined through three high-level steps:

1. Evaluate each application across several business and technical dimensions associated with a potential migration to accurately quantify the environment.
2. Identify the dependencies for each application using the locked, tightly coupled, and loosely coupled qualifications to determine any dependency-based ordering requirements.
3. Determine the organization's desired prioritization strategy to determine the appropriate relative weighting of the various dimensions.

If the organizational strategy is to minimize risk, then business criticality will have more weight in identifying the applications. If ease of migration is the strategy, applications that can be migrated via rehosting will have higher priority, as rehosting is a more straightforward process than other strategies. The outcome of planning should be an ordered list of applications for scheduling the cloud migration.

### Designing the application

During the design phase, your focus should be on successfully migrating applications and ensuring your application design meets the success criteria identified in the planning phase. You should also ensure your application is up to date after it has been migrated to the cloud. For example, if you are maintaining user sessions on the on-premises application server (so it can scale horizontally), make sure a similar architecture is implemented in the cloud after the migration, and define the success criteria accordingly.

During the design phase, you will identify the architectural gap and enhance your architecture to meet your application requirements. When you have multiple accounts, each account may have some level of relationship or dependency; for example, you can have a security account to ensure that all your resources comply with company-wide security guidelines.

When thinking about your application's network design, you need to consider the following:

- Network packet flows entering the boundaries of your application
- External and internal traffic routing
- Firewall rules for network protection
- Application isolation from the internet and other internal applications
- Overall network compliance and governance
- Network log and flow audit
- Separation of application risk levels, as per their exposure to data and users
- DDoS attack protection and prevention
- Network requirements for production and non-production environments
- SaaS-based multi-tenancy application access requirements
- Network boundaries at the business unit level in an organization
- Billing and implementation of the shared services model across the business unit

Depending on your connectivity needs, you can consider hybrid connectivity options with an on-premises system.

> **Note:** To build and maintain a secure, reliable, performant, and cost-optimized architecture in the cloud, you need to apply best practices. Review your cloud foundational architecture against cloud best practices before migrating to the cloud.

When migrating to the cloud, you can design your application architecture to leverage the global cloud infrastructure, improve proximity to your end users, mitigate risk, enhance security, and address data residency constraints. Systems expected to grow over time should be built on a scalable architecture that can support growth in users, traffic, or data without a drop in performance.

Keep components stateless where practical. When state is required, use an appropriate state store or a deliberately tested technique such as session affinity. Session affinity may be simpler for an existing application, but it can cause uneven load and complicate failover, so test it against your availability requirements. For applications processing vast amounts of data, consider distributed processing while accounting for its coordination and operational overhead.

Another approach to reducing the operational complexity of running applications is to use a serverless architecture. This type of architecture can reduce costs because you are neither paying for underutilized servers nor provisioning redundant infrastructure to implement high availability. In *Chapter 7*, *Cloud-Native Architecture Design Patterns*, you will learn more about serverless architecture.

The following diagrams show an example of a migration design from on-premises to the AWS cloud. The on-premises design is as follows:

![Figure 5.5 – On-premises architecture mapping](assets/fig_05_05.png)

*Figure 5.5 – On-premises architecture mapping*

The depicted architecture outlines a high-availability setup for a web application that is spread across multiple tiers, each with a specific role in processing user requests. Users access the application over the internet, with their requests evenly distributed by load balancers across a cluster of web servers. These servers serve the frontend content and may also perform some initial request processing.

Subsequently, more complex business logic is handled by a separate layer of application servers, which may interact with a database to retrieve and store data. To ensure data integrity and continuity, a standby database is maintained, ready to take over in case the primary database encounters issues.

This multi-tiered approach, with redundancy at both the web and application layers and a failover strategy for the databasaims to provide robustness against server failures and optimal performance even under high-traffic conditions.

Now you can map the same application to an AWS cloud design:

![Figure 5.6 – On-premises-to-AWS cloud architecture mapping](assets/fig_05_06.png)

*Figure 5.6 – On-premises-to-AWS cloud architecture mapping*

In *Figure 5.6*, as part of the cloud migration strategy, it was determined to rehost the web servers and introduce auto-scaling to provide elasticity to handle spikes in demand. Elastic load balancers were also added to distribute the incoming traffic to the web server instances. The application servers were migrated using the refactor method, and the database tier platform changed from a traditional database to the cloud-native **Amazon Relational Database Service (Amazon RDS)**. The entire architecture is distributed across multiple **Availability Zones**, and the database replicates to a standby instance in the second Availability Zone to provide high availability.

As an output of your design phase, you should create a detailed design document for the architecture of your application in the cloud. The design document should include details such as:

- **User account migration**: The user accounts that will be transferred during the migration process.
- **Network configuration**: The network setup required for the application in the new environment.
- **Access** *control* **lists**: A comprehensive list of users, groups, and applications requiring access to the migrated data.
- **Hosting details**: Where and how the application will be hosted post-migration.
- **Backup requirements**: The backup strategies and requirements specific to the application.
- **Licensing needs**: Any licensing requirements associated with the application.
- **Monitoring protocols**: The monitoring systems and protocols that will be in place.
- **Security measures**: The security measures and compliance standards that the application must adhere to.
- **Maintenance and patching**: Procedures for regular maintenance and patching schedules.

Ensure that you create a design document for each application. You must perform basic checks of cloud and application functionality during the migration validation phase.

### Executing application migration to the cloud

The migration execution step brings your plans to fruition. In the execution phase, you must define steps and configurations, as you will repeat them during the dev/test and production waves. Before executing the migration, ensure that you have a migration plan, identified sprint teams, migration waves, and schedules; that you have created a prioritized backlog; and that you have notified all application stakeholders about the migration schedule, timelines, and their roles and responsibilities.

You must also ensure that the target cloud environment is already set up with the foundational architecture and core services. You might have some application-specific pre-steps, such as performing a backup or sync before migration, shutting down the servers, or unmounting disks and devices from the server. Ensure that you have your essential components in place, including networking and firewall rules, authentication and authorization, and accounts. All need to be configured appropriately. You need to test your applications on the infrastructure to ensure that they have access to the required servers, load balancers, databases, authentication servers, and so on. You must focus on application logging and monitoring to measure performance post-migration.

Ensure you have good network connectivity with the cloud environment during migration. A good estimate of the amount of data to be migrated also helps you accurately estimate the time it will take to migrate your data to the cloud, given other factors such as bandwidth and network connectivity. You also need to understand the tools available to perform the migration. Given the number of devices on the market, you might need to narrow your selection criteria to align with your requirements and other constraints.

As you know, rehosting is often the fastest way to migrate your application to the cloud. When the application runs in the cloud, you can further optimize it to leverage all its benefits. By migrating your applications to the cloud using a lift-and-shift approach, you may realize cost and agility benefits sooner.

Depending on the migration strategy, you typically migrate either the entire server, including the application and the infrastructure it runs on, or only the application data. Let's look at how to migrate data and servers.

#### Data migration

**Cloud data migration** refers to moving data from one storage location to another. Most applications will require data storage throughout their progression into the cloud. Storage migration typically aligns with one of two approaches, but organizations may perform both at the same time:

- First, a single lift-and-shift move. This may be required before new applications can be started in the cloud.
- Second, a hybrid model weighted toward the cloud, which results in newly architected cloud-native projects with some legacy on-premises data. Legacy data stores may shift to the cloud over time.

However, your approach to migrating data will vary. It depends on factors such as the amount of data; network and bandwidth constraints; the data classification tier (e.g., backup, mission-critical, data warehouses, or archive), the level of data security; and the time you can allocate for the migration process.

Suppose you have extensive data archives or data lakes in situations where bandwidth and data volumes are unrealistic. In that case, you should lift and shift the data from its current location straight into a cloud provider's data center. You can do this by using dedicated network connections to accelerate network transfers or by physically transferring the data over the hard drive.

If your data stores can gradually migrate over time or when new data is aggregated from many non-cloud sources, consider methods that provide a user-friendly interface to the cloud storage service. These migration services can leverage or complement existing installations, such as backup and recovery software or a **storage area network** (**SAN**).

For a small-scale database, one-step migration is the best option, which requires you to shut down the application for a couple of hours to a few days, depending on the complexity of the workload. During the downtime, all information from the database is extracted and migrated to the destination database in the cloud. Once the database has been migrated, it must be validated against the source database to ensure no data loss. After that, a final cutover can be completed.

In the opposite case, if a system requires minimal downtime, a two-step migration process is more commonly used for databases of any size:

1. Information is extracted from the source database.
2. Data is migrated while the database runs. You can configure **change data capture** (**CDC**) to ensure that all data is migrated and that the application remains operational during migration.

In the entire process, there is no downtime. After completing the migration task, you can perform functionality and performance tests for connectivity to external applications or any other criteria as needed.

During this time, as the source database is still up and running, changes will need to be propagated or replicated before the final cutover. At this point, you would schedule downtime for the database, usually a few hours, and synchronize the source and destination databases. After all the change data has been transferred to the target database, you should perform data validation to ensure a successful migration and route application traffic to a new cloud database.

You might have mission-critical databases that cannot have any downtime. Performing such zero-downtime migrations requires detailed planning and appropriate data replication tools. You will need to use continuous data replication tools for such scenarios, such as AWS DataSync, Oracle GoldenGate, or NetApp SnapMirror. It is important to note that source database latency can be affected in the case of synchronous replication, as it waits for data to be replicated across all replicas before responding to the application.

You can use asynchronous replication if your database downtime lasts only a few minutes. With zero-downtime migration, you have more flexibility regarding when to perform the cutover since the source and target databases are always in sync.

### Server migration

There are several methods you can use to migrate a server to the cloud:

- The host or **OS cloning** technique involves installing an **agent** on the source system to clone its OS image. A **snapshot** is created on the source system and sent to the target system. This type of cloning is used for a one-time migration.
- With the **OS copy** method, all OS files are copied from the source machine and hosted on a cloud instance. For the OS copy method to be effective, the people and/or tools that execute the migration must understand the underlying OS environment.
- The **disaster recovery** replication technique deploys an agent on the source system to replicate data to the target. However, the data is replicated at the file system or block level. A few solutions continuously replicate data to target volumes.
- The disk volume is copied in its entirety with the **disk copy** method. Once the disk volume has been captured, it can be loaded into the cloud as a volume and then attached to a cloud instance.
- For VMs, you could use **agentless** techniques to export/import your VM into the cloud. With the **VM copy** method, the on-premises VM image is copied. If the on-premises servers are running as VMs, such as VMware or OpenStack, then you can copy the VM image and import it into the cloud as a **machine image**. The main benefit of this technique is the ability to repeatedly launch server backup images.
- Only the application's user data is copied with the user data copy method. Once the data has been exported from the original server, you can choose one of three migration strategies: repurchase, replatform, or refactor. The user data copy method moves application data without moving the operating system or application runtime. The team must understand the data model well enough to export, map, and import it into the target application. For example, when migrating an order system, copying order records alone is not enough: customer IDs, order items, payment status, and relationships between records must remain intact. It is OS-agnostic because it does not copy the source operating system, but the data must still be compatible with the target system.
- You can containerize your application and then redeploy it in the cloud. The **containerization method** copies both the application binary and user data. Once the application binary and user data have been copied, they can be run on a container runtime hosted in the cloud. Because the underlying platform differs, this is an example of a platform migration strategy.

Several migration tools can help you migrate servers, databases, files, and application portfolios to the cloud. For example, AWS Application Migration Service supports rehost migrations for physical, virtual, and cloud servers, while AWS Database Migration Service supports database migration and ongoing replication. Azure Migrate supports discovery, assessment, and migration planning for Azure. Google Cloud Migration Center helps with assessment, planning, and cost estimation for Google Cloud. Third-party tools from vendors such as NetApp, Dynatrace, OpenText, and others may also support discovery, replication, observability, or migration execution. You should choose tools based on workload type, downtime tolerance, security requirements, skills, and the operating model your team can support.

### Integrating, validating, and cutover

Migration, integration, and validation go hand in hand, as you want continuous validation while integrating with your application in the cloud.

#### Validation

The team starts by performing the necessary cloud functionality checks to ensure that the application is running with the proper network configuration (in the desired geolocation) and with designated traffic flow. Instances can start or stop as desired when the basic cloud functionality check is complete. It is advisable to verify that the server configuration (such as RAM, CPU, and hard disk) matches the intended configuration.

Some knowledge of the application and its functionality is required to perform these checks. When the primary check is complete, you can perform **integration tests** for the application.

#### Integration

Integration tests include checking integration with external dependencies and applications, such as ensuring the application can connect to Active Directory, CRM services, patch or configuration management servers, and shared services. For example, your application might have to communicate with an Active Directory server, a configuration management server, or shared services resources that are all external to the application. Your application may also need to integrate with external applications owned by your clients or vendors, such as a supplier receiving a feed from your APIs after a purchase order is placed.

When the integration is complete, you need to validate it by running unit tests, smoke tests, and **user acceptance tests** (**UATs**). The results from these tests help you get approval from the application and business owners.

The final step of the integration and validation phase includes sign-off from the application and its business owner, allowing you to cut over the application from on-premises to the cloud.

#### The cutover process

The next phase of cloud migration is the **cutover process**. In this phase, you take the necessary steps to redirect your application traffic from the source on-premises environment to the target cloud environment. Depending on the type of data or server migration (one-step, two-step, or zero-downtime migration), the steps in your cutover process may vary. Some factors to consider when determining a cutover strategy include the following:

- Acceptable downtime for the application
- The frequency of the data update
- Data access patterns, such as read-only or static data
- Application-specific requirements such as database syncs, backups, and DNS name resolutions
- Business constraints, such as the day or time during which the cutover can happen, and the criticality of the data
- Changing management guidelines and approvals

Live migration is most popular for migrating business-critical workloads. Let's learn more about it.

##### Live migration cutover

In this method, the data is continuously replicated to the destination, and you perform most of the functional validation and integration testing there while the application is still up and running. The following diagram illustrates a cutover strategy for live zero-downtime migration.

![Figure 5.7 – Live migration cutover using blue-green deployment](assets/fig_05_07.png)

*Figure 5.7 – Live migration cutover using blue-green deployment*

*Figure 5.7* depicts a hybrid cloud architecture used in a blue-green deployment strategy for a live migration cutover.

> **Note:** The idea behind blue-green deployment is that your blue environment is your existing production environment carrying live traffic. In parallel, you provision a green environment, which is identical to the blue environment other than the new version of your code. You will learn more about blue-green deployments in *Chapter 14*, *DevOps and Solution Architecture Framework*.

Here is how it works in the context of the diagram:

1. **Current setup (blue environment)**: The on-premises data center, located in Europe (Ireland), consists of web servers, application servers, and a database. It handles a certain percentage of user traffic (20%, as indicated).
2. **Target setup (green environment)**: The AWS cloud setup in the US East (Northern Virginia) region is the new environment being prepared to take over the entire traffic. This includes a cluster of Amazon EC2 instances for the web server fleet and another cluster for the application server fleet. Amazon RDS is used for the database.
3. **Traffic routing and distribution**: Amazon Route 53, a DNS service, routes user traffic between on-premises and AWS cloud environments. Initially, it is configured to send the majority of traffic (80%) to the AWS cloud environment, while the remaining traffic still goes to the on-premises data center.
4. **Data replication**: Data replication is continuously happening from the on-premises database to Amazon RDS in the AWS cloud to ensure data consistency and up-to-date information in the cloud environment.
5. **Live migration cutover**: During the cutover phase in a blue-green deployment, the new (green) environment in AWS is fully operational and is handling most of the traffic.
6. After thorough testing and confirmation that the new environment is stable and performing as expected, Route 53 will gradually shift 100% of the traffic away from the on-premises (blue) environment to the AWS cloud (green) environment.
7. The on-premises environment remains on standby during this phase. If any critical issues arise in the AWS cloud setup, traffic can be rerouted back to the on-premises servers to ensure service continuity.
8. **Completion**: Once the cutover is complete and the AWS cloud environment is handling all traffic, the on-premises infrastructure can be decommissioned or repurposed as needed.

This approach minimizes downtime and risk because the new environment is fully tested with live traffic before the old environment is decommissioned. It also provides an easy rollback strategy if issues arise during the cutover.

Initially, the application continues to run on both on-premises and cloud environments, distributing traffic between them. You can gradually increase traffic to cloud applications until all the traffic is directed to the new application, thus resulting in a cutover with no downtime.

The other most commonly used cutover strategies involve some downtime. You schedule downtime for the application, pause traffic, take the application offline, and perform the final sync using the CDC process.

After the final sync, it might be a good idea to perform a quick smoke test on the destination side to verify that all critical features are working as intended. At this point, you can redirect the traffic from the source to the application running in the cloud, thus completing the cutover.

> **Note:** Data is critical to sync and cut over during migration as it changes continuously when an application is live. You can use data migration tools such as AWS DMS and Oracle GoldenGate to perform one-time data migration of CDC data.

### Operating the cloud application

The operation phase of the migration process enables you to run and operate applications in the cloud to the level agreed upon with business stakeholders.

Most organizations typically already have guidelines defined for their on-premises environments. This operational excellence procedure will help you identify process changes and training needed to support cloud adoption goals.

The following are the IT operations that you would want to address in the cloud:

- Server patching
- Service and application logging
- Cloud monitoring
- Event management
- Cloud security operations
- Configuration management
- Cloud asset management
- Change management
- Business continuity with disaster recovery and high availability

IT organizations typically follow standards such as **Information Technology Infrastructure Library** (**ITIL**) and **Information Technology Service Management** (**ITSM**) for most of these operations. ITSM organizes and describes the activities and processes involved in planning, creating, managing, and supporting IT services, while ITIL applies best practices to implement ITSM. You need to modernize your ITSM practices to leverage the cloud's agility, security, and cost benefits.

Your job is not over after migrating to the cloud. Continuous optimization is required to use the full potential of the cloud. Before you look at optimization, you should also understand how generative AI and agentic AI can support migration activities.

## Using generative AI and agentic AI in cloud migration

Generative AI and agentic AI accelerate cloud migration by reducing manual analysis and helping teams work through large volumes of application, infrastructure, and operational information. For example, a migration team may have hundreds of applications, incomplete documentation, old dependency diagrams, change records, runbooks, and monitoring logs. An AI agent can summarize this information, identify missing details, and help the architect prepare questions for application owners.

During discovery, AI tools can help review configuration files, code repositories, **CMDB** data, monitoring metrics, and architecture documents. They can suggest likely dependencies, flag unknown interfaces, and help group workloads into migration waves. For example, if an e-commerce platform has a product catalog, checkout service, payment gateway, inventory system, and order management database, an AI-assisted analysis can help identify which components must move together and which components can be modernized separately.

During planning, generative AI can help create migration runbooks, draft cutover checklists, generate test cases, and summarize risks for review meetings. Agentic AI can go further by calling approved tools to collect inventory data, analyze code, map dependencies, compare cloud sizing options, check policy requirements, or update migration task status. This is useful when the agent operates within a governed workflow in which every action is logged, and important steps require human approval.

Cloud providers are also adding AI-assisted and agentic AI capabilities for migration and modernization. For example, AWS provides AWS Transform, an agentic AI service that helps accelerate the modernization of workloads, including Windows, mainframe, VMware, and custom code. AWS Transform uses specialized agents to support activities such as assessment, code analysis, dependency mapping, refactoring, decomposition, validation, and transformation planning. AWS also provides Amazon Bedrock for building generative AI applications and agents that can support migration assistants, documentation analysis, and governed automation. Microsoft Azure provides Azure Migrate for discovery, assessment, and migration planning. Google Cloud Migration Center helps teams assess, plan, and estimate migration options for Google Cloud.

You should use generative AI and agentic AI as accelerators, not as unchecked decision-makers. A tool may recommend that an application is suitable for rehosting, but you still need to verify latency, licensing, data residency, integration, security, and operational requirements. A migration agent may generate a cutover plan, but production execution should follow change management, rollback procedures, and business approval. This approach helps you gain speed while keeping migration risk under control.

After migration planning and execution, you should continue optimizing the application in the cloud. Migration is not the end of the cloud journey. The real value comes when you continuously improve performance, reliability, security, operations, and cost.

## Application optimization in the cloud

Optimization is an essential aspect of operating in the cloud, and this is a continuous process of improvement. In this section, you will learn about the various optimization areas. This book includes chapters dedicated to each optimization consideration. The following are the major optimization areas:

- **Performance**: Optimize for performance to ensure a system is architected to deliver efficient performance for a set of resources, such as instances, storage, databases, and space/time. You will learn more about architecture performance considerations in *Chapter 9*, *Performance Considerations*.
- **Security**: Continuously review and improve security policies and processes for the organization to protect data and assets in the cloud. You will learn more about architecture security considerations in *Chapter 10*, *Security Considerations*.
- **Reliability**: Optimize applications to achieve high availability and defined downtime thresholds, which will aid in recovering from failures, handling increased demand, and mitigating disruptions over time. You will learn more about architecture reliability considerations in *Chapter 11*, *Architectural Reliability Considerations*.
- **Operational excellence**: Optimize operational efficiency and the ability to run and monitor systems to deliver business value and continually improve supporting processes and procedures. *Chapter 12*, *Operational Excellence Considerations*, will teach you more about architectural operational considerations.
- **Cost**: Optimize the cost efficiency of an application or a group of applications while considering fluctuating resource needs. You will learn more about architecture cost considerations in *Chapter 13*, *Cost Considerations*.

As a quick overview of some major elements to consider, you need to understand what is currently being deployed in your cloud environment and the cost of each resource to optimize costs. You can proactively monitor your cloud costs by using detailed billing reports and enabling billing alerts.

You need to maintain and scale the infrastructure and pay for less as you offload more. Another way to optimize costs is by designing your architecture for elasticity. Make sure you right-size your resources, use auto-scaling, and adjust your utilization based on price and need. For example, it might be more cost-efficient for an application to use more small instances than fewer large instances.

Several architectural modifications can help improve your application's performance. One way to improve the performance of your web servers is to cache your web pages. You can write an application that lets you cache images, JavaScript, or even entire pages to provide a better experience to your users.

You can design n-tier and service-oriented architectures to scale each layer and module independently, thereby optimizing performance. *Chapter 6*, *Solution Architecture Design Patterns*, will teach you more about this architectural pattern.

You can design an agentic AI architecture by separating key responsibilities, including planning, execution, memory, tool access, policy control, evaluation, and human approval. This helps you build AI-enabled systems that are easier to secure, test, monitor, and improve over time. *Chapter 8*, *Agentic AI Application Design Patterns*, will teach you how to design these patterns using cloud platforms and open-source technologies.

Customers may want to retain an on-premises workload during cloud migration due to a phased approach or inability to migrate to the cloud due to application complexity or licensing issues. In such scenarios, you must build a **hybrid cloud** in which on-premises workloads can interact with cloud workloads and exchange information seamlessly. Let's learn about creating a hybrid cloud architecture in more detail.

## Creating a hybrid cloud architecture

With growing technological advancements, many large enterprises are moving their workloads to the cloud. However, it is often not possible to move entirely to the cloud on day one, and for most customers, this is a journey. Those customers seek a hybrid cloud model in which they maintain part of the application on-premises and need to communicate with the cloud module.

In a hybrid deployment, you must establish connectivity between the resources running in the on-premises and cloud environments. The most common hybrid deployment model pairs the cloud with existing on-premises infrastructure to extend and scale an organization's infrastructure into the cloud while connecting cloud resources to the internal system. The common reasons for setting up a hybrid cloud may include the following:

- You want to keep legacy applications running on-premises while you refactor and deploy to the cloud using a blue-green deployment model.
- A legacy application, such as a mainframe, may not have a compatible cloud option and has to continue running on-premises. It would be best if you had time to refactor the tech stack.
- You need to keep part of the application on-premises due to compliance requirements.
- To speed up migration, you want to keep the database on-premises and move the application server to the cloud.
- You want more granular control over part of the application.
- You want to ingest on-premises data into the cloud for analytics.

Public cloud vendors provide mechanisms for integrating a customer's existing infrastructure with the cloud, enabling customers to use the cloud as a seamless extension of their current infrastructure investments. These hybrid architecture capabilities allow customers to do everything from integrating networking, security, and access control to automating workload migrations and controlling the cloud from their on-premises infrastructure management tools.

As shown in the following diagram, with AWS Direct Connect, you can establish high-speed connectivity between your data center and the AWS cloud to achieve a low-latency hybrid deployment:

![Figure 5.8 – Hybrid cloud architecture with on-premises-to-cloud connectivity](assets/fig_05_08.png)

*Figure 5.8 – Hybrid cloud architecture with on-premises-to-cloud connectivity*

> **Note:** In the diagram, **VPC** refers to Amazon **Virtual Private Cloud**. A **VLAN** is a **virtual local area network**, **VGW** is **Virtual Private Gateway,** and **WAN** is a **wide area network**.

As shown in *Figure 5.8*, the AWS Direct Connect location establishes the connectivity between the on-premises data center and the AWS cloud. This helps you meet the customer's need for dedicated fiber-optic lines to an AWS Direct Connect location; the customer can opt for this fiber-optic line from a third-party vendor such as AT&T, Verizon, T-Mobile, or Comcast in the USA. AWS has a Direct Connect Partner in each region of the world.

At an AWS Direct Connect location, a customer or partner router connects to the AWS network through a dedicated or hosted connection. In the configuration shown in the diagram, a private virtual interface connects that link to the VPC through a **virtual private gateway** (**VGW**). The connection from the customer's data center to the Direct Connect location may be provided by a network provider, so the entire path should not be described as a dedicated fiber-optic line owned by AWS. As of October 2026, AWS lists dedicated connection port speeds of 1, 10, 100, and 400 Gbps; hosted connection speeds range from 50 Mbps to 25 Gbps, depending on the partner. These are connection speeds, not guaranteed application throughput ([https://docs.aws.amazon.com/directconnect/latest/UserGuide/connection_options.html](https://docs.aws.amazon.com/directconnect/latest/UserGuide/connection_options.html)). Direct Connect does not encrypt traffic by default. Where encryption is required, you can use an **IPsec** VPN over Direct Connect or evaluate **MACsec** for a supported physical link ([https://docs.aws.amazon.com/directconnect/latest/UserGuide/encryption-in-transit.html](https://docs.aws.amazon.com/directconnect/latest/UserGuide/encryption-in-transit.html)).

To effectively balance the risks and benefits of a hybrid cloud model, a comprehensive evaluation is necessary.

The benefits of a hybrid cloud model include:

- **Flexibility and control**: Hybrid clouds enable the use of public cloud scalability while retaining critical workloads on-premises to meet compliance and regulatory requirements.
- **Scalability**: Businesses can scale their IT resources on demand, ensuring they can handle peak loads without significant capital investment in physical infrastructure.
- **Enhanced resilience**: By distributing resources across multiple environments, a hybrid cloud strategy can improve overall system resilience and business continuity.
- **Innovation and experimentation**: A hybrid cloud model enables organizations to test new cloud technologies and services without disrupting core business applications that remain on-premises.

However, there are also risks, including:

- **Complexity**: A hybrid cloud environment is inherently complex, requiring sophisticated orchestration and networking capabilities to manage workloads across multiple platforms seamlessly.
- **Security concerns**: The increased surface area for potential attacks (due to the interconnection of public and private clouds) demands stringent security measures and constant vigilance.
- **Compliance challenges**: Adhering to regulatory standards becomes more difficult when data and applications are distributed across multiple cloud environments.
- **Cost management**: Without careful planning and monitoring, the operational costs of a hybrid cloud can quickly surpass budgeted expectations due to underutilized resources or shadow IT.

The decision to implement a hybrid cloud strategy should weigh these risks against the potential benefits and align with the organization's specific needs, capabilities, and strategic objectives.

As more cloud offerings from prominent vendors become available in the market, organizations may choose to adopt a multi-cloud approach. Let's learn about the multi-cloud strategy next.

## Taking a multi-cloud approach

Before the cloud existed, organizations used multiple vendors to use the best of the breed and avoid vendor lock-in. As more public cloud players enter the market, organizations seek to adopt a multi-cloud approach. A multi-cloud approach utilizes two or more public cloud providers to serve an organization's infrastructure and technology needs. The multi-cloud strategy could be a mix of major public cloud providers, including AWS, GCP, Microsoft Azure, and Oracle Cloud. Organizations can share their workload between clouds based on geographical availability, technical capabilities, and cost. They can also combine a multi-cloud approach with on-premises infrastructure.

Some of the significant advantages of adopting a multi-cloud strategy are as follows:

- **Vendor flexibility**: With multi-cloud, you can choose between vendors and retain your negotiation power, agility, and flexibility. In the event of a missed **service-level agreement** (**SLA**), you can switch to a better cloud provider.
- **Disaster recovery**: Another advantage is planning disaster recovery in the same region when one cloud provider has an outage; you can rely on other providers. Each cloud provider has its strengths, and you can pick the best services available across the cloud.

While the multi-cloud approach provides a competitive advantage to organizations, it also comes with challenges:

- One of the most prominent challenges is skill sets. It would help if you had people who understand multiple clouds while creating a workload hosting strategy, and, more than that, you need to replicate teams to dive deep into each cloud tech stack. Consider hiring a consultant or outsourcing your cloud management to global system integrators with a pool of human resources across the cloud.
- The other major challenge is coordinating data availability, security, and performance across multiple clouds. While each cloud vendor provides built-in security, cross-region applications, and cloud-native tools for performance, this area becomes the organization's responsibility regarding the cloud. You need to implement consistent data management across the cloud, moving data from one cloud to another and ensuring consistent performance.

A multi-cloud approach has advantages and disadvantages that you should evaluate before adopting it. The next section explains how CloudOps supports the ongoing management of cloud workloads.

## Implementing CloudOps

The **cloud operations model**, called **CloudOps**, is a framework of rules and guidelines that organizations establish, monitor, and adjust to manage costs, enhance efficiency, and mitigate security risks in their cloud infrastructure, security, and operations. This operational model is a guiding principle for aligning people, processes, and technology with cloud-related tasks, including security, budget management, and compliance across cloud workloads.

The CloudOps model provides several key benefits:

- **Unlocking speed and agility**: Organizations can harness the agility and rapid response capabilities inherent in cloud services, accelerating cloud adoption and application modernization efforts as part of their digital transformation journey.
- **Leveraging automation for efficiency**: Automation reduces manual errors and interventions by streamlining routine tasks, freeing up valuable resources and time.
- **Consistent governance at scale**: Cloud governance is maintained uniformly across environments, ensuring standardization and compliance throughout the organization.
- **Effective utilization of skilled personnel**: CloudOps enables them to focus on delivering business outcomes rather than on repetitive, manual tasks.
- **Avoiding cost overruns**: By utilizing automation and governance, organizations can avoid unexpected cost overruns and optimize cloud spending.

Effective management and governance help organizations maintain good cloud operations as they migrate. Cloud management and governance services can support faster delivery while maintaining control over cost, compliance, and security.

Cloud automation plays a pivotal role in enabling organizations to develop efficient cloud operations models by automating the creation, modification, and removal of cloud resources. The concept of on-demand cloud services promises flexibility, but in reality, many organizations still rely on manual processes to provision, test, identify the need for, and decommission cloud resources. These manual workflows can lead to labor-intensive tasks, potential errors, and increased costs.

Cloud automation requires initial effort, but it enables teams to perform complex tasks through repeatable workflows. In addition to reducing manual work, automation offers the following advantages:

- **Improved security and resiliency**: Automation helps enhance security by minimizing human error and ensuring proper implementation of security measures, such as setting up security credentials for newly added development environments. Additionally, automation enables recovery in the event of capacity-related issues, ensuring resilience and avoiding downtime.
- **Streamlined backup processes**: Automated backups ensure business continuity and customer trust during disaster recovery events, minimizing business losses. Automated backups eliminate the reliance on individuals to initiate backups, reducing the risk of data loss.
- **Enhanced governance**: Automation ensures comprehensive monitoring across environments, providing better governance by effectively tracking servers, databases, and access controls.

Cloud providers offer a range of services and third-party tools to support modern enterprises in implementing the CloudOps model, facilitating innovation, improved application performance, and faster response times to customer feedback, all while maintaining governance and compliance.

The CloudOps model encompasses several pillars: automation, governance, observability, security, compliance, cost, and operational response. Modern CloudOps should also consider how AI-assisted operations can help teams handle growing cloud complexity. Let's look at these next.

Modern CloudOps also includes AI-assisted operations. Operations teams can use generative AI to summarize incidents, explain alerts, draft post-incident reports, search runbooks, and recommend remediation steps. Agentic AI can help triage alerts or collect diagnostic information when it operates through approved tools, identity controls, and audit logs. You should still keep high-risk remediation actions behind approval workflows until the system has been tested and trusted in production.

You should connect CloudOps to FinOps, security operations, policy-as-code, and observability. Cloud environments change quickly, and manual governance does not scale well. Automated guardrails, cost budgets, drift detection, compliance checks, and incident workflows help the organization operate cloud workloads safely. AI can help analyze signals and reduce manual effort, but governance must remain part of the operating model.

### CloudOps pillars

When planning your CloudOps strategy, consider the full operating model. You need to provision and manage the cloud environment while balancing business agility, governance, safety, efficiency, and cost. A consistent CloudOps model helps you apply these controls across different infrastructure environments.

*Figure 5.9* illustrates the key pillars of the CloudOps model across the IT workload.

![Figure 5.9 – CloudOps pillars](assets/fig_05_09.png)

*Figure 5.9 – CloudOps pillars*

The fundamental CloudOps pillars are as follows:

1. **Set up governance**: Create a robust, well-architected, and multi-account cloud environment with guardrails to form the foundation for governance. Use the AWS Well-Architected Framework to review security, operational excellence, cost optimization, reliability, and performance controls.
2. **Enable compliance**: Continuously monitor compliance and configurations for your cloud resources, promptly remediate failures using automated methods, and gather evidence for audits to maintain adherence to industry regulations and internal policies.
3. **Provision and orchestrate**: Accelerate application and resource provisioning by using **infrastructure as code** (**IaC**) while maintaining consistency and compliance across the cloud environment.
4. **Monitor and observe**: Effectively measure and manage your applications and cloud resources, swiftly identifying and resolving issues to ensure optimal performance and reliability.
5. **Centralize operations**: Streamline and automate operational actions across your entire application portfolio, ensuring seamless execution while upholding safety, security, and compliance standards.
6. **Manage cost**: Use cost transparency, controls, forecasting, and optimization practices to manage cloud spending.

You can learn about each pillar in detail by referring to our other book: *AWS for Solutions Architects: Design and scale secure AWS architectures with GenAI strategies and real-world patterns, 3rd Edition*.

## Summary

As you learned in this chapter, cloud migration is not only an infrastructure movement. It is an architecture and operating model change. You learned how public, private, hybrid, and multi-cloud models shape design decisions, and how cloud-native architecture helps you build scalable, resilient, and flexible systems.

You also learned how to create a cloud migration strategy by selecting the right approach, such as rehost, replatform, relocate, refactor, reimagine, repurchase, retain, or retire. You explored the major migration steps, including workload discovery, analysis, migration planning, application design, data migration, server migration, validation, integration, cutover, and post-migration optimization.

You learned how generative AI and agentic AI can support cloud migration by helping teams analyze documentation, identify dependencies, generate runbooks, create test cases, and support CloudOps activities. These tools can improve speed and consistency, but you should use them with clear governance, human review, data protection, and approval controls.

Finally, you learned how hybrid cloud, multi-cloud strategy, and CloudOps help organizations operate modern workloads after migration. As a solutions architect, your goal is to choose the right migration path, reduce risk, modernize where it adds value, and design cloud operations that remain secure, reliable, cost-aware, and ready for continuous improvement.

In the next chapter, you will examine common solution architecture design patterns and learn when to apply them.

## Further reading

To learn more about the major public cloud providers, please refer to the following links:

- Amazon Web Services: [https://aws.amazon.com/](https://aws.amazon.com/).
  - AWS for Solutions Architects, 3rd Edition, by Saurabh Shrivastava, Neelanjali Srivastav, and Dhiraj Thakur: [https://www.amazon.com/AWS-Solutions-Architects-definitive-Architecture/dp/1836641931](https://www.amazon.com/AWS-Solutions-Architects-definitive-Architecture/dp/1836641931).
  - AWS Well-Architected Framework: [https://aws.amazon.com/architecture/well-architected/](https://aws.amazon.com/architecture/well-architected/)
- Google Cloud: [https://cloud.google.com/](https://cloud.google.com/)
  - Google Cloud Well-Architected Framework: [https://docs.cloud.google.com/architecture/framework](https://docs.cloud.google.com/architecture/framework).
- Microsoft Azure: [https://azure.microsoft.com/](https://azure.microsoft.com/)
  - **Azure Well-Architected Framework**: [https://learn.microsoft.com/en-us/azure/well-architected/](https://learn.microsoft.com/en-us/azure/well-architected/)
- **Oracle Cloud Infrastructure** (**OCI**): [https://www.oracle.com/cloud/](https://www.oracle.com/cloud/).
- Alibaba Cloud: [https://us.alibabacloud.com](https://us.alibabacloud.com)
- IBM Cloud: [https://www.ibm.com/cloud](https://www.ibm.com/cloud)
- Generative AI for Software Developers: Future-proof your career with AI-powered development and hands-on skills: [https://www.amazon.com/gp/product/1806671190/](https://www.amazon.com/gp/product/1806671190/).

