# Chapter 16: Architecting and Modernizing Legacy Systems with Agentic AI

Many organizations depend on legacy applications to process payments, manage policies, schedule manufacturing, maintain public records, and run other business-critical operations. These systems may be reliable, but their architecture can make change slow, integration difficult, and operations expensive. A system becomes a legacy concern when it can no longer support business needs at an acceptable level of speed, risk, and cost. Its age alone does not make it unsuitable.

Modernization is therefore an architecture and business decision, not a technology refresh by itself. You may retain a reliable core system, expose selected functions through APIs, move it to a supported platform, refactor parts of the application, replace a commodity capability, or reimagine the business process. The correct path depends on business value, dependencies, data, operational risk, skills, and the outcome you need to achieve.

Agentic AI changes how you can execute this work. Specialized agents can collect inventory, analyze source code, map dependencies, recover business rules, draft requirements, generate tests, and coordinate approved engineering tools. However, an agent does not own the modernization decision. Architects, domain experts, security teams, operations teams, and business owners must validate the evidence and remain accountable for the target architecture and production release.

For example, a bank may keep its proven account ledger on a mainframe while using Agentic AI to discover code and data dependencies related to payment exceptions. The team can recover the underlying rules, define a modern service boundary, generate specifications and tests, and move the capability in controlled waves. The ledger remains authoritative until reconciliation proves that the new implementation produces the required business outcome.

The following topics will be covered in this chapter:

- Learning the challenges of legacy systems
- Defining a strategy for system modernization
- Applying Agentic AI across the modernization lifecycle
- Looking at legacy system modernization techniques
- Selecting the right level of Agentic AI assistance
- Defining a cloud migration strategy for legacy systems
- Modernizing mainframes with the public cloud
- Operating an Agentic AI modernization factory
- Modernizing a payment exception capability

By the end of this chapter, you will be able to evaluate a legacy estate, select an appropriate modernization path, plan an incremental transition, and use Agentic AI to accelerate engineering without losing business knowledge, control, or accountability.

## Learning the challenges of legacy systems

A legacy application presents significant challenges for an organization. On the one hand, there are critical applications that an organization has used for decades. On the other hand, legacy applications hold back the organization's pace of innovation.

End users are seeking the most modern, technologically advanced applications in a highly competitive environment. All new features usually come with the latest software, and legacy applications limit your ability to add those features that benefit end users.

The following diagram shows some significant challenges that organizations face with legacy systems:

![Figure 16.1 – Challenges with a legacy system](assets/fig_16_01.png)

*Figure 16.1 – Challenges with a legacy system*

Before you dive into the solution, it is essential to understand the issues clearly. Let's explore the challenges of legacy systems in greater depth to understand them better.

### Difficulty in keeping up with user demand

Legacy constraints become visible when the business needs to launch a new channel, integrate with a partner, meet a regulatory deadline, or respond quickly to changing demand. For example, an e-commerce company may want to provide real-time order updates and personalized support, but its order system may expose information only through nightly files. The problem is not simply that the system is old. The problem is that its interfaces and release process cannot support the required customer experience.

Consider a bank whose legacy system supplies transaction data to a fraud-monitoring application through a nightly batch feed. If several suspicious transfers occur during the day, the monitoring application may not identify the pattern until the following morning, allowing further losses to accumulate. Publishing transaction events as they occur enables the bank to detect unusual activity sooner, alert customers and investigators, and apply additional checks to subsequent transactions. APIs can also give investigators access to current account and transaction details. This approach reduces the delay between suspicious activity and intervention while allowing the bank to modernize fraud monitoring without replacing its entire core banking system.

You should connect modernization to a measurable business outcome. Faster product releases, shorter onboarding time, fewer manual steps, better availability, and easier partner integration are stronger drivers than adopting a new technology for its own sake. This keeps the program focused when teams must choose which capabilities to modernize first.

A legacy system also challenges enterprise applications with an internal user base. An old system built on mainframes primarily uses the command line, which may not be user-friendly in the digital age. In contrast, new-generation workers demand a more user-friendly approach to perform their routine tasks. However, you may need more support from management, who may have worked with legacy systems for decades and are accustomed to them.

The technology at the core of large enterprises needs to be updated and comprises systems dating back decades. Organizations running their core systems on legacy, on-premises technology face severe challenges when enabling modern customer experiences. Many systems result from multiple mergers and acquisitions, creating fractured data silos, excessive infrastructure costs, increased technical debt, and slow development cycles. This creates inefficient processing and decision-making, a lack of business agility, poor customer responsiveness, and high maintenance costs. Under these conditions, it is challenging for IT to meet the modern needs of internal stakeholders and customers.

### Higher cost of maintenance and updates

Because legacy systems have been set up and have been working for decades, they may appear less expensive. But over time, the total cost of ownership is higher because support and updates for older systems are usually more expensive. Those updates are often unavailable out of the box, and lots of manual workarounds are required to maintain the systems. Most legacy systems are not automation-friendly, resulting in increased human effort.

A legacy estate may include proprietary products, legacy software, custom code, and specialized hardware. Cost grows when licenses, scarce skills, manual operations, duplicated data, and extended vendor support accumulate around the system. You should compare the complete operating model, including migration, testing, support, security, and the period in which old and new environments run together.

Legacy applications have been in operation for decades, and over time, many changes have been accommodated without removing unused code, resulting in significant technical debt. Any initiative to reduce technical debt could be risky due to unknown impacts and dependencies. As a result, organizations are forced to invest in unnecessary code and system maintenance for fear of breaking the system with any significant changes.

However, modernizing legacy systems may be costly due to unknown dependencies and outages. A careful **cost-benefit analysis** (**CBA**) should be conducted, and the **return on investment** (**ROI**) should be determined when deciding to proceed with modernization. Stakeholders need to see the immediate benefits of modernization in terms of cost or business value; otherwise, securing funding for legacy modernization can be challenging.

### Shortage of skills and documentation

Legacy environments often combine application code, schedulers, databases, transaction monitors, file transfers, and operational procedures that have evolved together. The challenge is not simply access to a particular server. It is the concentration of business knowledge in a small number of people and in artifacts that may not be documented or easy to test.

Often, legacy systems are decades old, and most of the workforce with the relevant skills to manage them has retired. Also, these systems may need documentation to record the years of work that went into them. Significant knowledge loss is possible as the old workforce rotates out and a new one comes in. A lack of knowledge makes changing the system risky due to unknown dependencies. Accommodating even small feature requests is challenging due to system complexity and skills shortages.

Technologies such as advanced analytics, ML, GenAI, and IoT are built on newer platforms. If these technologies do not integrate well with legacy systems, an organization may be unable to use their full capabilities. A modern system can also help attract people who want to work with current technologies, although development and training remain high costs.

Automation can reduce costs by eliminating repetitive human effort. Modern platforms support practices such as DevOps pipelines, automated code review, and continuous testing. A legacy system that cannot use these practices may require more manual effort and result in slower, less predictable releases.

### Vulnerability to corporate security issues

A legacy application becomes a security concern when the operating system, runtime, database, library, or protocol it depends on no longer receives security updates. Compensating controls can reduce immediate exposure, but they do not remove the need for a supported target state. Your assessment should identify unsupported components, privileged interfaces, embedded credentials, weak encryption, and controls that depend on manual work.

System health checks are often neglected in legacy applications, making them more vulnerable to attack. Skills shortages can also make continuous support difficult and leave vulnerabilities unaddressed for longer. A single vulnerability may expose the application, database, and critical information to attackers.

In addition to security vulnerabilities, legacy applications are complex to maintain due to compliance requirements. As regulations evolve to enforce tighter security around data handling and use, legacy systems require changes to meet local governance and compliance requirements.

For example, privacy regulations such as the European Union **General Data Protection Regulation** (**GDPR**) grant individuals' rights over their personal data, including the right to erasure in certain circumstances. A modern architecture can locate, classify, retain, and delete data through governed workflows. A legacy system may require manual searches across files, databases, archives, and downstream copies, which increases response time and compliance risk. Adhering to compliance requirements can lead to higher operational costs and more time-consuming maintenance.

### Incompatibility with other systems

In addition to end users, systems often need to integrate with one another. Those systems may be associated with different departments, clients, partners, or suppliers. The various systems need to exchange data in a standard, evolving format. Every few years, file and data format standards change to improve data exchange efficiency, and most systems need to adapt to adopt them. Hard-to-change legacy systems that stick to an old format could result in system incompatibility and a system your suppliers and partners may not want to use. The inability to accommodate standard needs adds significant business risk due to complex workarounds and lost productivity.

Adding a workaround for a simple business need may make a system more complex. A service-oriented architecture can make it easier to accommodate new requirements by adding services independently. Legacy systems are often monolithic, so adding a feature may require you to rebuild and test the entire system.

Modern architectures are API-oriented and can be easily integrated with other systems to offload heavy lifting. For example, a taxi-booking app uses Google Maps for **Global Positioning System** (**GPS**) navigation and Google or Facebook for user authentication. A lack of APIs makes these integrations more difficult in a legacy system, leading to complex custom code.

A legacy application may scale reliably but only in large, expensive units, or it may couple every function to the same release and capacity plan. If one business capability experiences higher demand, the organization may need to scale or test the complete platform. Modernization can introduce clearer service boundaries and independent scaling, but you should confirm that the additional network calls, distributed state, and operational complexity are justified.

Legacy applications may also depend on costly hardware and specific software versions. They may span multiple databases with duplicated data and similar functionality. Their monolithic architecture can make it difficult to consolidate workloads and use flexible cloud infrastructure. A decentralized design can allow teams to select a software stack for each service instead of using one stack for every function, although the added diversity must be managed.

### Benefits of system modernization

System modernization can provide the benefits shown in the following diagram:

![Figure 16.2 – Benefits of legacy system modernization](assets/fig_16_02.png)

*Figure 16.2 – Benefits of legacy system modernization*

The following are the significant benefits of application modernization:

- **Customer satisfaction**: Current platforms can support a better UI, **user experience** (**UX**), and omnichannel experience. Consumers expect real-time access to information from different devices and locations. A responsive UI can be deployed across laptops, tablets, and smartphones, improving the customer experience.
- **Adaptable architecture**: Modernizing your application can make business capabilities easier to change as customer, regulatory, and integration needs evolve. No architecture is permanently future-proof, so you should design clear boundaries, supported platforms, automated tests, and an operating model that can continue to evolve.
- **Business adaptability:** Modernization can reduce the time needed to introduce new customer journeys, partner integrations, analytics, generative AI, or agentic AI capabilities. The value comes from making business capabilities easier to change and govern, not from adding technology that has no clear outcome.
- **Application reliability and performance**: Every new software API and operating system version tries to address and improve performance issues. Using the latest software and hardware helps you achieve better performance, scalability, and high availability. Application modernization helps you reduce operational outages and enhance security.
- **Ability to use cutting-edge technologies**: Legacy systems prevent you from getting insights from data that could help you grow your business. By modernizing your database and creating a data lake, you can leverage big data and ML to gain a wide range of insights. This also helps you retain employees when people get the opportunity to work with new technologies.
- **Cost and operational efficiency**: Modernization can reduce manual work, eliminate duplicate systems, reduce extended support, and improve capacity utilization. It can also create new cloud, SaaS, networking, and engineering costs. You should validate savings against the total cost of ownership and measure whether the new architecture reduces the cost per business transaction or service outcome.

By migrating legacy core systems, organizations can modernize them to reduce the cost of ownership, automate manual back-office processes, eliminate data silos, improve the customer experience, and launch new market-facing applications faster.

Legacy system modernization can provide significant benefits, but it is complex and may require substantial effort. A careful assessment helps determine the right approach. The next section examines the available modernization techniques.

Let's now consider how to define a modernization strategy.

## Defining a strategy for legacy system modernization

Often, a legacy system gets left out of an enterprise's overall digital strategy, and issues get addressed as needed. A reactive approach prevents organizations from achieving overall system modernization and the associated benefits.

If your legacy system has serious business challenges, such as security and compliance issues, or cannot meet a business need, you can take a **big-bang approach**. In this approach, you build a new system from scratch and shut down the old system. The approach is risky, but it may be necessary when the existing system cannot meet the business need.

The other approach is a **phased approach**, in which you upgrade one module at a time while keeping both the old and new systems running. A phased approach is less risky but takes longer and may be more expensive, as you need to maintain both environments while increasing network and infrastructure bandwidth. It also adds integration overhead to keep both systems in sync.

Approaching your application portfolio, prioritizing specific applications, and having an overall plan are the first steps. As you use the cloud, you design a new operating model and end up with a combination of tools. You can use third-party tools to frame your needs and tool preferences. And finally, you can use a consulting partner to complete migration and modernization projects more successfully and quickly. Taking any of these approaches can provide various benefits once an application is modernized.

## Applying agentic AI across the modernization lifecycle

Agentic AI is better treated as an execution capability than as a modernization strategy. It can coordinate models, code analyzers, repositories, documentation services, test tools, workflow engines, and enterprise systems under defined policies. You still need to decide which business outcome matters, which capability should change, which risks are acceptable, and who approves each transition.

A practical modernization lifecycle connects each activity from discovery to business rule extraction, domain decomposition, code generation, testing, data migration, deployment, and operation. These activities produce evidence that becomes the input to the next one. This structure helps you avoid a common failure: code is converted before the team understands the business capability, data ownership, operating model, or target architecture.

- Align the modernization program with measurable business outcomes, risk limits, funding, and executive ownership.
- Build an evidence base from application inventory, source code, data definitions, interfaces, runtime activity, incidents, runbooks, and stakeholder knowledge.
- Select a disposition for each capability, such as retain, retire, encapsulate, rehost, replatform, refactor, rearchitect, replace, or reimagine.
- Define the target architecture, data ownership, integration contracts, security controls, operating model, and coexistence boundaries.
- Reverse-engineer the selected capability into traceable business rules, dependencies, data flows, and acceptance criteria.
- Forward-engineer approved specifications into code, APIs, data mappings, infrastructure, pipelines, tests, documentation, and runbooks.
- Validate business equivalence, security, performance, reliability, data reconciliation, and support readiness before production cutover.
- Operate the modernized capability, retire legacy components safely, and use production evidence to prevent the target from becoming the next legacy system.

Agentic AI provides the most value in evidence-heavy, repeatable work, such as dependency discovery, business rule extraction, documentation, requirement generation, test creation, and comparison of source and target outcomes. It provides moderate value for architecture options, wave planning, data mapping, and cutover preparation, as these activities depend heavily on organization-specific constraints. It should not independently approve a target architecture, accept regulatory risk, authorize an irreversible data change, or move production traffic.

As a solutions architect, you should design the modernization process as a governed workflow. Give agents narrow roles and approved tools. Store state and evidence outside the model. Require source references for important conclusions, use deterministic checks where possible, and place human approval before high-risk actions. *Chapters 4* and *8* explain the agentic AI principles and application patterns behind these controls. This chapter applies them to legacy modernization.

### Assessment of a legacy application

An organization may operate multiple legacy systems, with each system containing tens of thousands or even millions of lines of code. Large financial institutions in the United States may have accumulated tens of millions of lines of COBOL programming code across banking, payment, lending, and reporting systems. Modernizing such an environment requires you to align every investment with business strategy, customer value, operational risk, and expected return.

You may be able to reuse some components, expose existing functions through APIs, refactor selected modules, replace parts with managed services, or rebuild the application completely. However, you should not select a modernization approach based only on the age or size of the codebase. Your first step is to assess the system and understand its business capabilities, dependencies, data flows, interfaces, security requirements, operational history, and technical condition. This assessment provides the evidence you need to decide what to retain, retire, rehost, replatform, refactor, replace, or reimagine.

In the assessment phase, the solutions architect needs to make the system easier to assess more quickly and enable informed decision-making. Assessments can be completed in days or weeks, depending on the size and complexity of your workload. The following points are the primary areas that solutions architects need to focus on when conducting an assessment:

- **Technology assessment**: You need to understand the technology stack used by the existing system. If the current technology is outdated and lacks vendor support, you might need to replace it. Consider upgrading if a better version of the technology becomes available. Often, newer versions are backward-compatible, with minimal changes required.
- **Architecture assessment**: Understand the overall architecture and how it supports future change. A minor technology upgrade may be sufficient in some cases, but a monolithic or inflexible architecture may require more substantial changes. Assess cost, scalability, availability, performance, and security, then identify the changes needed to align the application with business needs.
- **Code and dependency assessment**: Legacy systems often contain hundreds of thousands of lines of code in a monolithic architecture. Tightly coupled modules make the system difficult to change, and code that appears unused in one module may affect another module if removed without due diligence. The code may have been written decades ago and may need regular refactoring and review. Even if the technology and architecture remain suitable, determine whether the code can be upgraded and maintained and whether the UI needs to be updated.
- **Operational assessment**: Review release management, code review and approval processes, production support procedures, development and test requirements, security controls, inbound and outbound integrations, and job schedulers. Document ownership, dependencies, support responsibilities, and recovery procedures to ensure the modernized application can be deployed and operated reliably while preserving essential business workflows.

As a solutions architect, you want to determine the dependencies across various modules and code files. Modules may be tightly coupled, and you must define an approach to perform simultaneous upgrades when modernizing the overall architecture. During your assessment, you may find the following patterns:

- First, identify applications that no longer support a current business capability, duplicate another system, or have no active owner. These applications may be candidates for retirement after you confirm data retention, legal, integration, and reporting obligations.
- Second, determine whether a **software as a service** (**SaaS**) or managed product can replace a commodity capability such as collaboration, customer relationship management, human resources, or service management. Repurchasing can reduce custom maintenance, but you still need to evaluate integration, identity, data portability, compliance, configuration complexity, and long-term subscription cost.

For applications that remain important, you can rehost, replatform, refactor, rearchitect, replace, or reimagine them. For example, an organization may move a supported application to cloud infrastructure, adopt a managed database, or redesign a monolith around business domains. *Chapter 5*, *Cloud Migration and Hybrid Cloud Architecture Design*, explains migration strategies in detail. This chapter focuses on how you apply them to legacy modernization.

### Using agentic AI for portfolio and application assessment

A traditional assessment often depends on spreadsheets, interviews, and manually assembled diagrams. Agentic AI can accelerate this work by collecting evidence through approved connectors and analysis tools. An assessment workflow may inspect a configuration management database, source repositories, build files, scheduler definitions, database catalogs, API specifications, monitoring telemetry, incident records, and support documentation.

The output should be an evidence-backed application record, not an unverified summary. For each application, capture the business capability, owner, users, technology, code size, dependencies, data classification, service objectives, change frequency, incident history, operating cost, support risk, and modernization constraints. Important findings should include a source reference and a confidence indicator so that a reviewer can verify how the agent reached its conclusion.

For example, a bank may appear to have one card-dispute application. At the same time, runtime activity shows that the process also depends on a nightly settlement job, a shared customer file, a document archive, and a manual operations queue. An agent can correlate these artifacts and propose the complete dependency boundary. Application owners and operations experts should confirm the result before the team assigns a disposition or migration wave.

Use the assessment to create a modernization backlog organized by business function rather than by server alone. A server inventory is useful for infrastructure planning, but it does not indicate which components must change together to preserve a customer journey or a transaction. Business-function boundaries make it easier to prioritize value, compare modernization options, and define a pilot with measurable outcomes.

If you choose to modernize, focus on applications that differentiate your business. Let's now define the modernization approach.

### Defining the modernization approach

Stakeholders may not see an immediate incentive to modernize an application. You therefore need to choose a cost-effective method and show results early.

The following diagram shows the modernization approach:

![Figure 16.3 – The legacy application modernization approach](assets/fig_16_03.png)

*Figure 16.3 – The legacy application modernization approach*

After the assessment, document the current architecture, business capabilities, dependencies, data flows, service levels, and operational controls. Evaluate tools only after you understand the problem. A short **proof of concept** (**POC**) can validate assumptions about code conversion, data migration, integration, performance, or deployment. It should use a representative, difficult part of the system rather than an isolated demonstration.

- **Architecture-driven modernization**: The architecture-driven approach is required to achieve the most agility. Often, an architectural approach is language- and platform-independent by applying modern microservice, cloud-native, and agentic AI patterns, giving the development team greater flexibility to innovate. You may choose this approach if your assessment shows that you need significant architectural changes. Start by implementing the most critical feature, then build a POC that highlights the gaps and the required effort. Take the microservices approach to achieve scalability and ensure better integration with other systems, depending on your legacy application.
- **System re-engineering**: Use reverse engineering to recover the current behavior, then define a maintainable target architecture and forward-engineer the new implementation. This approach fits a complex system whose business capability remains valuable but whose code and structure cannot support long-term change. During phased delivery, old and new modules must coexist through controlled interfaces and reconciled data.
- **Migration and incremental enhancement**: Use this approach when the application still supports the business but the platform limits supportability, automation, or capacity. You may first move the workload to a supported environment and then modernize selected components. This can provide an early infrastructure benefit, but it does not remove architectural debt unless later phases are funded and governed.

As you migrate and modernize, consider the IT domains that may require substantial redesign. Developer operating system environments affect patch management. Security, networking, and identity can offer opportunities to improve scalability, resilience, and cost. Storage, backup, and database tools may also change as applications move to the cloud. Finally, modernize monitoring and management tools and plan for the required training and reskilling. The next section examines the main modernization strategies.

### Planning modernization waves and target architecture

A modernization wave should represent a deployable business capability with known dependencies, not an arbitrary collection of servers. Start by creating a graph that connects programs, jobs, data stores, interfaces, users, service levels, and business functions. Agentic AI can help assemble and query this graph, but domain experts must confirm the presence of hidden operational dependencies and manual steps.

Select an early wave that is valuable enough to prove the architecture and bounded enough to control risk. Avoid choosing only a trivial application, as it will not test the factory's difficult parts. The pilot should include requirements for representative code, data, integration, security, performance, deployment, support, and rollback.

Define the target architecture before code generation begins. Record domain boundaries, API and event contracts, transaction ownership, data stores, identity, network paths, observability, resilience, deployment, and support responsibilities. A coding agent can implement an approved design, but it should not invent a different architecture independently for each generated service.

Most critical systems need a coexistence period. During that period, decide which system is authoritative for each data element and business action. Define how old and new components exchange data, how duplicate events are prevented, how results are reconciled, and how traffic returns to the source system if the target fails. These temporary interfaces are part of the architecture and require the same security and operational review as the final state.

Use exit criteria for every wave. Typical criteria include approved requirements, traceability to source behavior, automated test coverage, reconciled data, achieved performance objectives, completed security review, operational runbooks, trained support teams, a tested rollback path, and accountable business approval. This gives the program an objective basis for increasing production traffic.

## Looking at legacy system modernization techniques

Based on your application analysis, you can take several approaches to upgrading a legacy system. Migration through rehosting is often the most straightforward because it does not require changes to the application. However, a simple migration may not solve the long-term problem and may offer limited modernization benefits.

You can take a more complex approach, such as rearchitecting or redesigning the entire application if the system no longer meets business needs. The following diagram illustrates the impact of the various methods:

![Figure 16.4 – Legacy system modernization techniques](assets/fig_16_04.png)

*Figure 16.4 – Legacy system modernization techniques*

Let's examine the various modernization techniques shown in the preceding diagram.

### Encapsulation, rehosting, and replatforming

Encapsulation is the most straightforward approach. If the system is business-critical and needs to communicate with other applications running on the latest technology, you should use this approach. With encapsulation, you need to build an API wrapper around your legacy system, allowing other business applications to communicate with it. An API wrapper is a common approach in which you migrate your applications to the cloud while keeping the legacy application in the on-premises data center for modernization in a later phase. You can choose the encapsulation option if your legacy code is well-written and maintained but, again, you cannot benefit from technology advancements and hardware flexibility.

Rehosting moves an application to compatible hardware or a new hosting environment while preserving its existing architecture and execution environment. Existing application binaries can be retained when the target processor architecture, operating system, and runtime dependencies remain compatible. The migration may still require configuration changes, data movement, integration updates, and operational testing. Rehosting therefore depends on compatibility; it does not imply that mainframe binaries can run unchanged on any cloud platform.

Moving mainframe applications to a distributed environment using Rocket Software tooling is better described here as replatforming. This involves porting and recompiling existing source code for the target environment, then running the resulting binaries within a compatible Rocket runtime. The approach preserves much of the application's business logic, but does not preserve the original mainframe binaries. AWS explicitly describes Rocket-based migration as replatforming and explains that existing COBOL and PL/I applications are recompiled, with limited source-code changes where compatibility permits.

Organizations may choose rehosting to meet a data center exit or hosting-contract deadline, then modernize the application in a later phase. It can provide infrastructure benefits sooner, while architectural constraints and technical debt remain until subsequent modernization work addresses them.

Replatforming makes targeted changes to move an application to a supported platform without redesigning its core architecture. You may upgrade the operating system, runtime, database, or middleware as part of the move. For example, you can move an application from an unsupported server and database release to currently supported versions, then rebuild and test its binaries. This improves supportability, but the application may still retain its original coupling and release constraints.

Although the preceding three approaches are the simplest, they may not provide the full benefits of an application upgrade. The following approaches make more extensive changes to the application.

### Refactoring and rearchitecting

Refactoring improves the internal structure of an application while preserving its expected business behavior. You may remove duplicated logic, separate tightly coupled modules, improve automated tests, update libraries, replace fragile code, and introduce clearer interfaces. Refactoring can prepare an application for future architectural changes, but it should be guided by documented business rules, regression tests, and measurable outcomes.

Refactoring improves the internal structure of an application while preserving its expected business behavior. You may remove duplicated logic, separate tightly coupled modules, improve automated tests, update libraries, replace fragile code, and introduce clearer interfaces. Refactoring can prepare an application for future architectural changes, but it should be guided by documented business rules, regression tests, and measurable outcomes.

In mainframe modernization, automated refactoring may include converting COBOL applications into functionally equivalent Java applications. However, this is more than a line-by-line translation. The transformation must also address **Job Control Language** (**JCL**) jobs, **Customer Information Control System** (**CICS**) transactions, data structures, database access, batch processing, screens, interfaces, and operational dependencies. AWS Transform for mainframe refactor, which incorporates AWS Blu Age capabilities, supports automated transformation of COBOL-based workloads into Java applications while preserving functional equivalence. You can learn more about AWS Transform for refactor here: [https://docs.aws.amazon.com/m2/latest/userguide/refactoring-m2.html](https://docs.aws.amazon.com/m2/latest/userguide/refactoring-m2.html).

Automated conversion can reduce modernization time, but it may also carry legacy technical debt into the new environment. The generated Java code may preserve COBOL-style control flows, data structures, variable names, and transaction assumptions. This type of code is sometimes informally called JOBOL because it looks like Java but behaves like COBOL. Java developers may find it difficult to maintain, while COBOL developers may no longer clearly recognize the implementation.

You should therefore evaluate generated code for readability, modularity, testability, performance, security, and alignment with modern development standards. Establish quality gates for code complexity, test coverage, dependency use, and architectural boundaries. Automated transformation can provide a faster starting point, but engineering teams still need to validate the business behavior and improve the resulting code before treating it as a maintainable modern application.

Rearchitecting changes how application components are organized, deployed, and integrated while preserving the required business capabilities. Unlike refactoring, which primarily improves the internal code structure, rearchitecting changes the system boundaries and interaction patterns. For example, you may decompose a monolithic application by business domain, expose selected capabilities through stable APIs, introduce events for asynchronous processing, or separate transactional workloads from reporting and analytics.

Consider a legacy banking application that manages customer accounts, payments, statements, and notifications within one mainframe system. Instead of rewriting the entire application at once, you can expose account information through APIs, move notifications to an event-driven service, and gradually extract payment processing into an independently deployable domain service. This incremental approach allows you to deliver business value while the mainframe continues to support capabilities that have not yet been modernized.

Rearchitecting can improve scalability, release independence, fault isolation, and integration with digital channels. However, it also introduces distributed data management, network latency, service discovery, observability, security, transaction consistency, and operational complexity. You must define service boundaries carefully, establish systems of record, design failure and retry behavior, and provide end-to-end monitoring. The target architecture should solve clear business and technical problems rather than replacing a well-understood monolith with an unnecessarily complex distributed system.

### Redesigning and replacing

Redesigning is the most extensive approach. You may choose it when the legacy system cannot meet current business needs and incremental changes are insufficient. Redesigning requires you to rebuild the system while preserving the required business scope.

The following diagram shows a legacy mainframe system migrating to AWS Cloud:

![Figure 16.5 – Legacy mainframe system modernization to the cloud](assets/fig_16_05.png)

*Figure 16.5 – Legacy mainframe system modernization to the cloud*

The preceding diagram shows one possible target, not a required destination for every mainframe workload. You may retain a stable system of record and modernize the experience and integration layers first. When you do rebuild a capability as a cloud-native service, validate transaction behavior, data consistency, security, performance, operational support, and rollback before moving production traffic. *Chapter 5* explains the broader cloud migration decision process.

Redesigning a legacy system is usually a long-term program that requires significant investment, specialized skills, extensive testing, data migration, and organizational change. Before starting such a program, evaluate whether a SaaS platform or a **commercial off-the-shelf** (**COTS**) product can meet the business requirements with lower implementation risk and a shorter time to value.

For example, when modernizing a mainframe-based banking ledger or core banking capability, you may evaluate a cloud-native platform such as Thought Machine. An insurance company may use Pega to implement case management and workflow automation through a low-code platform, or evaluate Guidewire for core insurance capabilities such as policy administration, billing, and claims management. These products may reduce the need to rebuild standard industry functions, but they can also introduce licensing costs, configuration constraints, integration complexity, data migration risk, and vendor dependency.

Conduct a detailed CBA before deciding whether to redesign or purchase. Compare implementation costs, licensing, customization, integration, migration, compliance, operations, vendor support, time to market, and long-term flexibility. This comparison helps you determine whether to build a differentiated capability, buy a standardized capability, or adopt a hybrid approach that combines a packaged platform with custom services.

### Reimagining the business capability

Reimagining goes beyond moving or converting legacy code. You first recover the business intent from the existing system, then design the target capability around current customer, product, data, and operational needs. The target may introduce modern user experiences, real-time APIs, event-driven processing, new domain boundaries, and Agentic AI-assisted functions that did not exist in the source application.

You should not reimagine every workload. A stable transaction or batch capability may be better suited to retention, replatforming, or refactoring. Reimagine the capabilities where the existing business process, functional model, or architecture prevents meaningful change. Refactoring uses a more deterministic, functionally equivalent conversion path that largely preserves the existing business logic and application structure. Redesigning goes further by changing component boundaries, data models, interfaces, and interaction patterns. For example, you may decompose a mainframe monolith into domain-aligned services, introduce APIs and events, and replace batch processing with near-real-time workflows.

Reimagining starts with the desired business capability rather than the existing application structure. It extracts business rules, domain knowledge, dependencies, and requirements from the legacy system, then uses those artifacts to forward-engineer a new application and target architecture. In simple terms, refactoring changes the technology, redesigning changes the architecture, and reimagining changes how the business capability is delivered.

As shown in the following diagram, the reimagine workflow has three connected phases.

![Figure 16.6 – Reimagining a mainframe workload with AWS Transform](assets/fig_16_06.png)

*Figure 16.6 – Reimagining a mainframe workload with AWS Transform*

As shown in the preceding diagram, in the reverse-engineering phase, an Agentic AI-based modernization tool, such as AWS Transform for mainframe, analyzes source artifacts, including COBOL, PL/I, JCL, copybooks, transaction definitions, data stores, and available operational records. It can produce technical documentation, business-rule extractions with acceptance criteria, application decomposition, data lineage, and a data dictionary. These artifacts turn code and operational evidence into a structured description that business and technical reviewers can examine.

In the forward-engineering phase, the approved artifacts are provided to a coding agent, such as Kiro, Claude Code, Codex, Cursor, or another enterprise-approved development tool. The team first generates specifications, domain boundaries, API contracts, data models, and implementation tasks. A software architect and an application subject-matter expert should validate these specifications before code generation begins, because an error in the specifications can propagate to every generated service and test.

After the specifications are approved, the coding agent can help generate application code, database artifacts, automated tests, infrastructure-as-code, and delivery pipeline definitions. The deployment and test phase then combines code review, automated testing, integration testing, data reconciliation, performance testing, user acceptance testing, and human verification. The application is ready for production only when the target behavior is traceable to approved business rules, and the required operational controls have been demonstrated.

Use a progressive modernization pattern rather than replacing the complete estate at once. You can transform a bounded business capability, run the new and legacy implementations together, and then eliminate the old component after the target is proven. During coexistence, define application-to-application, application-to-data, and data-to-data integration carefully. Data ownership, transaction boundaries, latency, duplicate processing, reconciliation, and rollback become primary architecture concerns.

For example, a bank may have a mainframe product system that applies pricing and eligibility rules through online programs and nightly jobs. Reverse engineering can recover those rules, data relationships, and acceptance criteria. The architecture team can then define bounded services for product eligibility and pricing, while an agentic coding tool helps create APIs, events, code, tests, and infrastructure. The bank can route a controlled portion of requests to the new services, compare outcomes with the mainframe, and expand traffic only after business and operational validation.

This approach preserves valuable business knowledge without allowing the current implementation to dictate the future design. It also creates a clear division of responsibility. Specialized analysis recovers the source behavior, architects and domain experts approve the target specification, coding tools accelerate implementation, and governed delivery processes control testing and production release.

## Selecting the right level of agentic AI assistance

Use agentic AI heavily where the work is large, evidence-driven, and repeatable. Good examples include repository analysis, dependency mapping, business-rule extraction, documentation, specification drafting, test generation, code transformation, data mapping, and comparison of source and target results. These activities can be decomposed into bounded tasks and reviewed against observable evidence.

Use agentic AI as decision support where the answer depends on business priorities or incomplete organizational knowledge. Portfolio disposition, domain decomposition, target architecture, wave sequencing, operating model, and total cost of ownership require trade-offs that an agent can analyze but should not own. The architect should review assumptions and record the final decision in an architecture decision record.

Keep deterministic workflows and accountable humans in control of irreversible or regulated actions. Production cutover, destructive data changes, financial reconciliation acceptance, security exceptions, and retirement of a system of record should require explicit approvals and be supported by tested procedures. An agent can prepare evidence, execute approved checks, and update status, but the workflow should enforce the **decision boundary**.

## Defining a cloud migration strategy for legacy systems

Cloud platforms are a common modernization target. They can provide elastic infrastructure, managed services, automation, and global reach, but moving an unchanged application may preserve the same release, data, and integration constraints. Use the migration decision process from *Chapter 5*, then define which legacy capabilities should be retained, moved, modernized, replaced, or reimagined.

AWS, Microsoft Azure, Google Cloud, and other platforms provide infrastructure, container, serverless, database, integration, data, and AI services that can support a modern target architecture. Select services based on workload requirements and operating capability. Avoid mapping every legacy component to a cloud service before you understand the business boundary and data ownership.

In the previous section, you learned various legacy system modernization techniques and their application in moving to the cloud. The flow illustrated in the following diagram will help you decide whether to use cloud migration to modernize your legacy application:

![Figure 16.7 – Cloud migration path for legacy system modernization](assets/fig_16_07.png)

*Figure 16.7 – Cloud migration path for legacy system modernization*

The diagram presents a sequential approach to selecting a legacy application's migration or modernization strategy. It first assesses ongoing business value, including strategic, operational, and compliance needs. Applications without continuing value are retired only after checking retention obligations and dependencies. Applications may also be retained when constraints or recent investment justify deferring modernization.

For applications proceeding with modernization, the flow evaluates business requirements and technical fit. It considers Repurchase for a suitable commercial replacement, Reimagine when new capabilities justify rebuilding, Rehost when existing binaries meet target needs on compatible infrastructure, Replatform when platform or runtime adaptations are sufficient, and Refactor when code or architectural changes are required.

Replace a commodity capability when a managed product meets the requirement and its data, integration, identity, and commercial terms are acceptable. Reimagine the capability when the current business process is the main constraint. Some systems must remain on-premises due to latency, hardware, regulatory requirements, or unresolved dependencies, so the target may remain hybrid for an extended period.

Perform a **total cost of ownership** (**TCO**) analysis to understand the costs and potential benefits of moving to the cloud. Include the following:

- **Infrastructure costs**: Compare the costs of on-premises infrastructure, including servers, storage, networking, and data center facilities, against the cloud services expenses.
- **Maintenance and administrative costs**: Factor in the costs of maintaining and managing on-premises infrastructure, such as IT staff salaries, compared with managed services in the cloud, which reduce the need for in-house management.
- **Scalability and flexibility**: Evaluate the cost implications of the cloud's ability to scale resources up or down based on demand, which can lead to cost savings compared to the fixed costs of on-premises infrastructure.
- **Licensing and subscription costs**: Include software licenses and cloud service subscriptions.
- **Migration costs**: Consider the one-time costs of migrating workloads to the cloud, including data transfer costs, tooling, and potential downtime.
- **Security and compliance**: Assess the costs of achieving and maintaining security and compliance standards across on-premises and cloud environments.

Use a representative, difficult module from the legacy application for a POC before starting the full project. A detailed POC that covers critical business cases can help you identify gaps and reduce migration risk.

When evaluating cloud compatibility, several key factors should be considered. First, assess the architectural fit, ensuring the application's design adheres to cloud principles such as scalability, resilience, and decoupling. Next, identify any dependencies on specific hardware or local resources that the cloud may not optimally support. It is also crucial to confirm that the cloud environment can meet the application's performance requirements, taking into account factors such as network latency and resource availability. Additionally, ensure that the application's security and compliance demands can be fully met in the cloud.

Finally, evaluate whether migration is cost-effective and aligned with the organization's financial objectives. These factors help you determine whether the application is suited to a cloud environment and make an informed migration decision.

Documentation and support are critical to application maintenance. Let's examine them in more detail.

### Documentation and support

Prepare documentation and support plans for the long-term sustainability of the new system and the gradual migration to it. Document coding standards that everyone can follow, and maintain architecture documents as working artifacts. Keeping the system and its documentation current can help prevent it from becoming the next legacy system.

Prepare a comprehensive runbook for the new and old systems. You may need to retain the old system until the new one supports all required business functions and operates satisfactorily. Update the runbook during the transition, and make sure operational knowledge is documented rather than held only by individuals.

Keep architectural decisions, interface contracts, data mappings, test evidence, and support procedures up to date throughout the transition. *Chapter 17*, *Solution Architecture Document*, explains how to structure and maintain the architecture documentation. Training and knowledge transfer should cover both the target system and the temporary hybrid state used during migration.

## Modernizing mainframes with the public cloud

Mainframes are among the legacy workloads still running on-premises in many organizations. Let's learn about how to migrate them to the cloud.

### Migrating standalone mainframe applications

Let's assume that there are two applications, A and B, that are standalone mainframe applications. Each application consists of programs and subprograms that it uses exclusively.

Because the applications are self-contained, you can group the COBOL programs and subprograms by application for code refactoring, as shown in the following diagram:

![Figure 16.8 – Mainframe modernization for a standalone application](assets/fig_16_08.png)

*Figure 16.8 – Mainframe modernization for a standalone application*

The diagram illustrates an automated refactoring path in which code, data, and dependencies are converted to a modern language, data store, and framework, while preserving the business behavior. Automated conversion can accelerate engineering, but functional equivalence must be demonstrated through regression testing, data reconciliation, performance testing, and domain owner review.

Refactored applications are deployed on containers provisioned and managed by AWS Fargate. Fargate is a serverless compute engine for containers that works with both Amazon ECS and Amazon EKS. Here, mainframe database tables and mainframe files are migrated with the application.

After grouping, you can migrate applications A and B in the same or different waves. In either case, package the refactored modern components for each application and deploy them together in a runtime environment. After migration, retire the on-premises mainframe applications and their components. Let's look at more complicated scenarios where multiple applications share code.

### Migrating mainframe applications with shared code

Let's assume mainframe applications A and B run shared code called program `AB`. You need to perform an impact analysis of the shared program `AB` to migrate applications A and B and program `AB` together. Based on the impact analysis, identify the number of dependent applications that use shared programs, such as program AB. You need to complete a business domain analysis to determine whether the shared program can be aggregated into a domain with applications and exposed as an API as one of the domain services. Let's look at some approaches you can take to decouple the applications in preparation for migration.

#### Application decoupling using a standalone API

Using this approach, you instantiate a standalone API by converting the shared COBOL program `AB` into a Java program. You can use the provided automated refactoring tools to generate network APIs for the program, minimizing refactoring effort. You can take this approach when the shared program can be instantiated as a standalone service. The remaining components of applications A and B are refactored into Java and migrated to the cloud. You can migrate the applications in the same wave, as shown in the following diagram:

![Figure 16.9 – Migration of shared program applications using a standalone API](assets/fig_16_09.png)

*Figure 16.9 – Migration of shared program applications using a standalone API*

In this approach, you must refactor both applications with their respective programs and migrate them to the cloud. You need to use the impact analysis report from the analysis phase to help developers and teams identify the refactored applications that call the shared program `AB`. Replace the inner program call with network API calls to the shared program `AB`. After the migration, retire the on-premises mainframe applications and their components.

#### Application decoupling using a shared library

In this approach, the shared program `AB` is converted into a standard Java library and packaged with the migrated applications. Use this approach when the shared program is a supporting library rather than a standalone service. The remaining components of applications A and B are refactored into Java programs and migrated to the cloud.

Maintain the source code in an enterprise version control platform. Teams that depend on the shared library should use reviewed changes, versioning, automated tests, and compatible release policies. After migration, retire the original components only when all callers, operational procedures, retention obligations, and rollback requirements have been addressed.

When applications are too big to be grouped into the same migration wave, you can migrate them in multiple waves and maintain service continuity during the migration. With this approach, you can modernize your applications in phases without bundling them. Migrating your applications in separate waves decouples them without requiring significant code changes in the mainframe.

#### Application decoupling using message queues

In this approach, the shared program `AB` is converted into a Java program and migrated to the cloud as part of application A. A message queue is used as an interface between the refactored application in the cloud and the legacy application on-premises. Using this approach, you can break up tightly coupled mainframe applications into producers and consumers, making them more modular and independent. The additional advantage is that you can migrate the applications in different waves.

Use this approach when mainframe applications can communicate with migrated cloud applications through a message queue. Confirm that the queuing architecture meets the mainframe applications' business requirements because this approach changes the existing architecture.

You should take the message queue approach if applications not part of the first wave require longer migration times, usually months, to the cloud. When applications are too big to be grouped into the same migration wave, you can migrate them in multiple waves, as shown in the following diagram, and maintain service continuity during migration.

![Figure 16.10 – Migration of shared program applications using a message queue](assets/fig_16_10.png)

*Figure 16.10 – Migration of shared program applications using a message queue*

As shown in the preceding diagram, you need to follow these steps for migration:

1. Migrate (refactor) application A with its associated programs to the cloud while application B continues to reside on-premises.
2. Refactor application A (in the cloud) to communicate with application B (on-premises) through a message queue.
3. Refactor application B on-premises to replace the shared program with a proxy program that sends and receives messages from application A through the message queue.
4. After successfully migrating application A, retire the on-premises application A and its components, including the shared program. Application B and its components continue to run on-premises.
5. In the next set of migration waves, migrate application B and its components. The loosely coupled queuing architecture continues to interface between applications A and B in the cloud. This reduces the refactoring effort for application B without impacting application A.

As a best practice, you should perform code analysis to produce a dependency map for the mainframe applications and identify the list of programs shared by applications. After that, group applications that share the same programs for the same migration wave to reduce program calls between the on-premises environment and the cloud. At the planning stage, run an impact analysis to identify applications that share programs with the application you plan to migrate, and select the correct decoupling patterns for application migration. In this section, you used the AWS example for mainframe modernization. Let's take a detailed look at the benefits of the public cloud for mainframe modernization.

### Benefits of using the public cloud for mainframe modernization

Leveraging the public cloud for mainframe modernization offers numerous benefits, including enhanced scalability, flexibility, and cost savings. The cloud's pay-as-you-go model reduces capital expenditure, while its advanced services facilitate innovation, especially in areas such as AI, ML, and analytics. Cloud environments also provide improved disaster recovery capabilities and the opportunity to redesign applications to be more resilient and adaptable to changing business needs. Let's look at some of the key benefits of the cloud migration of a mainframe workload:

- **Workload-aligned scalability**: You can move variable or customer-facing workloads to elastic cloud services while retaining stable high-volume transaction processing where it performs well. This lets you scale at the capability level rather than assuming every mainframe workload needs the same target.
- **Cost transparency and optimization**: Cloud services can convert some capital investment into usage-based operating costs and reduce selected infrastructure tasks. Savings are not automatic. Compare software licenses, data transfer, dual-running, managed services, engineering, and support through a complete total cost of ownership analysis.
- **Flexibility and agility**: Cloud services allow businesses to quickly experiment and deploy new applications. A company could, for instance, swiftly test a new customer service application in various markets without a lengthy setup process.
- **Innovation acceleration**: Cloud providers offer AI, ML, and analytics services. For example, a retailer could use these services to analyze consumer data and personalize marketing strategies, which may be harder to introduce on a traditional mainframe.
- **Improved disaster recovery**: Cloud platforms have built-in redundancy and backup solutions. For example, a financial institution can ensure continuous operation and data integrity, even in a local disaster.
- **Resource optimization**: The cloud enables more efficient use of computing resources. A company might use cloud services to run applications only when needed, reducing idle computing resources common in mainframe environments.
- **Faster time-to-market**: Cloud agility shortens the development cycle. A mobile app developer can quickly deploy and update apps, staying ahead in a competitive market.
- **Global reach**: With data centers worldwide, cloud services allow businesses to deploy applications close to their users. An online streaming service, for example, can provide low-latency content to users globally.
- **Modern security integration:** Cloud platforms provide identity, encryption, logging, policy, and security services that can strengthen the target architecture when they are configured correctly. Security remains a shared responsibility, and the modernization program must preserve mainframe-grade controls while addressing new cloud risks.
- **Easier integration with modern technologies**: The cloud simplifies integration with modern apps and services. A healthcare provider, for example, could integrate cloud-based AI diagnostics tools with its patient management system, a task that would be complex and resource-intensive in a mainframe environment.

Modernize mainframe applications incrementally to reduce risk and produce early evidence.

Now AWS has launched a new agentic AI service called AWS Transform for mainframe, which uses specialized agents and purpose-built analysis to support portfolio assessment, business-function discovery, source-code analysis, dependency mapping, documentation, business-rule extraction, decomposition, traceability, and testing to reimagine applications. The Assess and Reimagine workflows can produce a business-function catalog and development-ready requirements with acceptance criteria and traceability to source evidence. Human input is required when the service needs clarification, approval, or issue resolution.

Use AWS Transform as part of a governed modernization factory rather than as an automatic code converter. Generated artifacts should retain traceability to source programs and business requirements. Domain experts should approve the extracted rules and decomposition, architects should approve the target design, engineering teams should review the generated code, and release teams should compare the source and target outcomes before production traffic is moved.

## Operating an agentic AI modernization factory

An agentic AI modernization factory connects portfolio assessment, reverse engineering, architecture, forward engineering, data migration, testing, deployment, and operations through a controlled workflow. Specialized agents can perform narrow tasks and call approved tools, while a workflow service stores state, approvals, evidence, and checkpoints outside the model. This makes the process repeatable across applications and modernization waves.

The factory should use both deterministic and probabilistic components. Static analyzers, compilers, schema validators, security scanners, reconciliation rules, and test frameworks produce repeatable evidence. Foundation models help interpret unfamiliar code, connect information across artifacts, draft specifications, and generate candidate implementations. Human reviewers resolve ambiguity and remain accountable for business, architecture, security, and production decisions.

The following diagram shows the full flow. It begins with a legacy estate and turns recovered knowledge into a modernization path, approved target architecture, generated software, validation evidence, a phased release, and ongoing improvement. Governance applies at every stage, not only before deployment.

![Figure 16.11 – Agentic AI-assisted legacy modernization factory](assets/fig_16_11.png)

*Figure 16.11 – Agentic AI-assisted legacy modernization factory*

As shown in the preceding diagram, the factory starts by collecting code, data definitions, batch jobs, interfaces, documentation, tickets, and operational records. Reverse engineering converts these artifacts into traceable knowledge. The team then selects the modernization path and defines a target architecture before forward engineering begins. Generated software passes through business-equivalence testing, data reconciliation, security review, performance testing, and operational readiness. A pilot and phased cutover limit risk, while governance keeps business owners and technical teams accountable.

### Portfolio assessment and business-function discovery

At portfolio scale, the first task is to determine where to start. Infrastructure inventory alone is not enough because a single business function may span multiple applications, jobs, databases, files, and manual procedures. Build a business-function catalog that connects technical components to outcomes such as customer onboarding, payment settlement, policy renewal, order fulfillment, or claims adjudication.

An assessment agent can query approved inventory and analysis tools, group related components, identify missing owners, and surface concentration risks. It can also compare modernization scenarios based on complexity, dependencies, business criticality, support risk, and expected value. Treat these recommendations as a starting point. Confirm them with application owners, domain experts, operations teams, and current runtime evidence.

The main deliverable is a prioritized backlog with an explicit disposition and rationale for each business function. Include the current cost and risk, the expected outcome, the dependency boundary, the target option, data concerns, coexistence needs, and evidence gaps. This gives executives a business view and gives delivery teams a technically grounded starting point.

### Reverse engineering the existing system

Reverse engineering works from the current implementation toward an understandable specification. You can use specialized agents and analysis tools to summarize programs, create call graphs, identify data access, map online and batch flows, recover business rules, and highlight duplicated or unreachable code. Combine source analysis with scheduler definitions, database metadata, runtime telemetry, interface records, incidents, and interviews because source code alone may not explain every operating rule.

A reliable workflow creates deterministic ground truth before asking a model to interpret it. For example, a static analyzer can identify every update to an `account-balance` field and trace the variables and calls that influence it. The model can then explain the behavior in business language and draft acceptance criteria. This is more defensible than asking a general coding assistant to summarize a large repository without complete context.

Treat generated documentation as a hypothesis that needs evidence. Every important rule, dependency, and data relationship should link to a source file, line, schema, job, log, or operational record. A reviewer should be able to challenge a statement and inspect the supporting artifact. This is especially important when a rule affects money, eligibility, safety, privacy, or regulatory reporting.

For an insurance policy system, reverse engineering may reveal that renewal eligibility is calculated by a batch job, adjusted by an online transaction, and overridden through a manual operations file. If the team converts only the online program, the new service can be technically correct but wrong in business context. A complete evidence model prevents this failure.

### Turning evidence into requirements and target architecture

Recovered rules are not yet part of the design target. Convert approved evidence into technology-independent requirements with testable acceptance criteria. A requirement should specify the trigger, inputs, decision rule, expected result, exception behavior, affected data, and source evidence. Technology-independent requirements give you freedom to choose a target architecture without carrying every legacy implementation detail forward.

Use domain-driven design to organize related rules and data around business capabilities. The target may use microservices, a modular monolith, events, APIs, or a combination. Do not assume that every mainframe program must become a separate microservice. Fine-grained services can create distributed transactions, high network traffic, difficult testing, and excessive operational overhead. Choose boundaries from business ownership, transaction consistency, change patterns, scale, and team responsibility.

Define an architecture specification that coding agents can follow consistently. Include approved languages and frameworks, API standards, event conventions, data ownership, identity, error handling, observability, resilience, deployment, security, and testing requirements. Store this specification in version control and review changes through the same process used for application code.

Structured requirements form the handoff between reverse and forward engineering. They reduce the risk that an agent invents missing behavior or optimizes away a control that looks unusual but exists for a valid business reason. They also provide traceability from source behavior to generated code and tests.

### Forward engineering the modernized system

Forward engineering starts from approved requirements and target architecture, then creates the new implementation. Agentic coding tools can assist with service specifications, code, API definitions, database artifacts, event schemas, automated tests, infrastructure as code, pipeline definitions, documentation, and runbooks. The agent should work inside a repository with scoped credentials and approved build, test, and security tools.

Use small, reviewable changes rather than generating a complete application in one step. A practical sequence is to create the service contract, data model, acceptance tests, implementation, integration adapters, infrastructure, and operational controls. Compile and test after each bounded change. This produces evidence early and makes failures easier to diagnose.

Generated code is not production evidence by itself. Require peer review, static analysis, software composition analysis, secret scanning, security testing, unit and integration tests, performance tests, and business-equivalence tests. For a financial transaction, compare balances, fees, rounding, posting order, exception handling, and audit records between the source and target.

Keep repository history, requirement identifiers, tool outputs, and reviewer decisions. If a test fails, the team should be able to determine whether the cause is an incorrect recovered rule, a weak specification, generated code, a data mapping, or the test itself. This traceability turns AI-assisted development into an engineering process that can be reviewed and repeated.

### Modernizing data, integrations, and coexistence

Application code is only one part of modernization. Legacy data may be stored in relational databases, hierarchical stores, indexed files, message queues, archives, and partner files. Create a data catalog and lineage view that identifies meaning, ownership, quality, sensitivity, retention, and every consumer. An agent can help draft mappings and detect inconsistencies, but data owners must approve semantic changes.

Choose a migration method for each data set. Bulk copy may fit historical data. Change data capture can keep source and target synchronized during coexistence. API-based access may be safer when the source must remain authoritative. Event publication can decouple new consumers. Avoid uncontrolled bidirectional updates, as conflict resolution becomes difficult and can compromise transaction integrity.

Define integration contracts between the legacy and modernized components. APIs work well for synchronous requests that need an immediate response. Events and queues work well for asynchronous work and phased decoupling. File transfer may remain necessary for a period, but it should use explicit schemas, validation, encryption, replay, and reconciliation controls.

During coexistence, record which system owns each business action and data element. Use correlation identifiers, idempotency keys, versioned schemas, and reconciliation reports. If an agent creates migration scripts or mappings, validate them with masked or synthetic data before any production execution. State-changing data operations should remain deterministic and approval-gated.

### Testing, cutover, and rollback

Modernization testing must prove business behavior, not only code coverage. Build a regression corpus from production scenarios, known exceptions, regulatory cases, batch boundaries, and historical defects. Use source-to-target comparison where possible. AI can help generate test cases and explain differences, but deterministic assertions and business reviewers should decide whether the result is acceptable.

Test the complete operational model. Verify security, performance, reliability, recovery, observability, deployment, support, and data reconciliation. Include malformed input, unavailable dependencies, duplicate events, interrupted batches, expired credentials, and rollback. For long-running jobs, confirm checkpoint and restart behavior so a recovery does not repeat a financial or customer action.

Use a pilot, dual-run, shadow traffic, or controlled canary release based on the workload. Compare business outcomes between the source and target before increasing traffic. Define measurable cutover criteria and a time-bounded rollback decision. A rollback plan must include code, configuration, data, messages, and any external actions that have already been completed.

An agent can assemble evidence, run approved tests, summarize differences, and recommend whether a gate is ready. The release workflow should enforce the gate, and accountable owners should approve production changes. Do not allow a model response alone to authorize a cutover or declare reconciliation complete.

### Governing an agentic AI modernization program

A modernization agent may be able to read source code, create branches, run builds, access test data, and call deployment tools. Apply least privilege by role and environment. Separate assessment, coding, testing, and deployment permissions. Production credentials should not be available to a general coding agent, and high-risk tool calls should require approval through a controlled workflow.

Protect proprietary code, personal data, secrets, and regulated records. Define where prompts and artifacts are processed, whether data is retained by the provider, how logs are filtered, and which repositories and datasets an agent can access. Use masked or synthetic test data where possible, and prevent retrieved documents or repository content from overriding system policy.

Evaluate agent outputs at each stage. Measure dependency discovery accuracy, rule coverage, source traceability, requirement completeness, code maintainability, test effectiveness, security findings, reconciliation differences, and human correction rate. A faster workflow is not successful if it produces weak evidence or shifts more effort into review and rework.

Maintain separation of duties. Domain experts approve business meaning. Architects approve target boundaries and quality attributes. Security teams approve controls. Data owners approve mappings and retention. Engineering teams approve code. Operations teams approve support readiness. Business owners approve production acceptance and retirement of the legacy capability.

## Modernizing a payment exception capability

Consider a bank whose payment exception process uses COBOL transactions, nightly JCL jobs, Db2 tables, message queues, shared files, and a manual operations screen. The business wants real-time payment status, faster rule changes, and APIs for digital channels. However, replacing the mainframe ledger in one release would introduce significant risk. The bank therefore modernizes the exception process while keeping the mainframe Db2 ledger as the authoritative payment record.

The following diagram shows a three-layer target architecture connected to the existing mainframe through governed APIs, events, and adapters.

![Figure 16.12 – Phased architecture for modernizing a mainframe payment exception capability](assets/fig_16_12.png)

*Figure 16.12 – Phased architecture for modernizing a mainframe payment exception capability*

As shown in the preceding diagram, the Agentic AI layer handles work that requires interpretation and reasoning. An exception-triage agent collects evidence, a fraud-and-risk agent identifies suspicious signals, and an operations copilot explains the recommendation to a human reviewer. These agents can use Amazon Bedrock and Amazon Bedrock AgentCore, but they cannot access the ledger directly. All actions must pass through AgentCore Gateway, Amazon API Gateway, or another governed integration service.

The deterministic service layer controls business execution. AWS Lambda can run the payment exception, fee calculation, and ledger integration services, while AWS Step Functions manages case state and human approvals. Calculations, authorization checks, retries, and ledger postings remain deterministic. The ledger adapter uses idempotency controls to prevent duplicate postings when the same request is retried. Reconciliation compares expected transactions with ledger records to detect missing, duplicate, or inconsistent entries and flag them for investigation or correction.

The data layer stores the state required by the modernized application. Amazon Aurora PostgreSQL provides an **atomicity, consistency, isolation, and durability** (**ACID**)-compliant database for exception cases, workflow state, and decisions. Amazon S3 and Amazon OpenSearch Service store policies and supporting evidence, while Amazon EventBridge distributes status events. Amazon CloudWatch and AWS CloudTrail support monitoring and auditability. During this phase, Aurora is authoritative for the exception workflow, while the mainframe Db2 ledger remains authoritative for financial transactions.

You can implement this architecture gradually. Start by discovering dependencies and recovering business rules from the legacy system. Define the target services and interfaces, generate and review the new application artifacts, replay historical exceptions, and reconcile every ledger interaction. Begin production adoption through shadow processing, then move a small approved segment to the new services before increasing traffic.

This architecture establishes a clear responsibility boundary. Agentic AI collects evidence and recommends actions. Deterministic services perform calculations and controlled transactions. Humans approve high-risk decisions and release gates. This allows you to modernize faster without transferring financial accountability to the model.

## Summary

In this chapter, you learned that a legacy system is defined by business and architecture constraints, not by age alone. You learned how to connect modernization to measurable outcomes, build an evidence-backed assessment, classify business functions, and select an appropriate path such as retaining, encapsulating, rehosting, replatforming, refactoring, rearchitecting, replacing, or reimagining.

You also learned how Agentic AI can support the full modernization lifecycle. Specialized agents can accelerate portfolio analysis, dependency discovery, business-rule extraction, requirements, target specifications, code, data mappings, tests, and operational evidence. The strongest designs combine deterministic analysis and validation with model-based interpretation and human accountability.

You examined mainframe modernization, shared-code decoupling, coexistence, migration waves, data reconciliation, phased cutover, and rollback. The AWS Transform example showed how specialized agents can create traceable modernization artifacts and hand approved requirements to coding environments such as Kiro or Claude Code. Product automation can increase speed, but the organization remains responsible for business behavior, security, architecture, data, operations, and production acceptance.

A modernization program produces architecture decisions, interface contracts, data mappings, requirement traceability, test evidence, migration plans, runbooks, and support responsibilities. In *Chapter 17*, you will learn how to organize and maintain this information so the architecture remains understandable throughout delivery and operation.

