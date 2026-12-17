# Chapter 7: Cloud-Native Architecture Design Patterns

As you design modern applications, cloud-native architecture helps you build systems that can scale, recover, change, and operate efficiently in the cloud. It is not only about moving applications to cloud infrastructure. It is about using managed services, automation, APIs, events, observability, security controls, and operational practices to help your teams deliver business capabilities faster and more safely.

This chapter covers common cloud-native design patterns, practical design considerations, and anti-patterns you should avoid. You will also see how these patterns provide the foundation for newer workloads such as generative AI applications, agentic AI workflows, real-time analytics, and event-driven systems.

You will learn about the following topics in this chapter.

- What is cloud-native architecture?
- Building serverless architecture
- Building stateless and stateful architectural designs
- Creating a microservice architecture
- Reactive architecture
- Building queue-based architecture
- Pipes-and-filters architecture
- Creating event-driven architecture
- Backend for frontend pattern
- Applying cloud-native patterns to generative AI and agentic AI workloads
- Cloud-native architecture anti-patterns

By the end of this chapter, you will understand how to choose cloud-native architecture patterns based on scalability, reliability, security, cost, operational maturity, and business needs. You will also understand how these patterns support modern AI-enabled applications without compromising governance and operations.

## What is cloud-native architecture?

In *Chapter 5*, *Cloud Migration and Hybrid Cloud Architecture Design*, you were introduced to various strategies for cloud migration, including lift-and-shift, replatform, repurchase, retire, and others. To fully leverage the cloud's advantages and pricing models, it is crucial to adopt a cloud-native architecture**. Cloud-native architecture** is a design approach for building and running applications that harnesses the benefits and capabilities of cloud computing to the fullest extent. It involves crafting applications to be efficient, scalable, and resilient in dynamic cloud environments.

Cloud-native applications are developed with principles that use cloud services, automation, and modern delivery practices. The key characteristics of cloud-native architecture include:

- **Microservices**: Cloud-native applications are often composed of smaller, loosely coupled services. Each microservice handles a specific business capability and can be developed, deployed, and scaled independently.
- **Serverless computing**: Cloud-native applications often use serverless computing when the workload is event-driven and can run without provisioning or managing servers. This allows developers to focus on application logic while the cloud provider handles scaling, availability, and infrastructure operations.
- **Elasticity and scalability**: Cloud-native applications can scale up or down based on demand, enabling efficient resource utilization and cost savings. This is achieved through automatic scaling and load balancing.
- **Resilience and fault tolerance**: Cloud-native applications are designed to withstand failures. They incorporate practices such as redundancy, automated recovery, and fault tolerance mechanisms to ensure continuous operation even in the face of failures.
- **Automation**: Cloud-native architectures emphasize automation across various processes, including deployment, scaling, monitoring, and recovery. Automation reduces manual intervention, increases efficiency, and reduces the risk of human errors.
- **DevOps practices**: Cloud-native development encourages close collaboration between development and operations teams, promoting a culture of continuous integration, continuous delivery, and rapid iteration.
- **Statelessness**: Cloud-native applications are designed to be stateless, meaning each component does not rely on a server's local state. This enhances scalability and allows for easier horizontal scaling.
- **API-first**: APIs are crucial in cloud-native architecture. Applications are designed with clear, well-documented APIs, enabling communication between microservices and facilitating integration with other services.
- **Continuous monitoring and improvement**: Cloud-native applications are continuously monitored for performance, reliability, security, and cost. Logs, metrics, traces, alerts, and user experience signals help teams identify issues and improve the system over time.
- **AI-ready operations**: Modern cloud-native systems increasingly include generative AI services, model gateways, retrieval services, event processors, and agent workflows. These components should follow the same principles of automation, least-privilege access, observability, scaling, and failure isolation as the rest of the application.

When transitioning applications to the cloud, it is not merely about moving them as-is. It is an opportunity to use cloud features more effectively. With pay-as-you-go pricing, you pay only for the resources you use, aligning costs with actual consumption. You can scale up or down with demand without investing in fixed infrastructure, but you must plan provisioning carefully to avoid overprovisioning and unnecessary costs.

The global infrastructure available in the cloud is another significant benefit. You can deploy your application closer to users in multiple regions, reducing latency and improving the user experience. This reach allows you to serve users in more locations without investing in physical data centers worldwide.

The shift from **capital expenditure** (**CapEx**) to **operational expenditure** (**OpEx**) is a significant financial advantage in the cloud. Rather than making upfront investments in hardware and maintenance, costs are spread out over time. This aligns better with budget planning and allows you to allocate resources more efficiently. However, with distributed teams and applications, cost management becomes a challenge. It is crucial to establish effective cost-control measures across different teams.

Cloud-native architecture allows organizations to fully harness the benefits of cloud computing, including scalability, flexibility, and cost-effectiveness. Consider an example media-streaming application to highlight the distinctions and advantages of a cloud-native architecture with a serverless approach compared to an on-premises architecture.

In a cloud-native architecture, the media streaming application is designed using microservices and serverless computing. Different aspects of the application, such as user authentication, content recommendation, video encoding, and storage, are each developed as separate microservices. These microservices are encapsulated as serverless functions, allowing them to execute in response to specific events or triggers. For instance, video encoding functions can be automatically invoked when a new video is uploaded, and content recommendation functions can respond to user interactions. Managed cloud services handle databases, storage, authentication, and even the execution of serverless functions.

The media streaming application is hosted on the company's servers and infrastructure in an on-premises architecture. The monolithic application handles all tasks, including authentication, content serving, and video processing. Scaling requires manual intervention and additional hardware procurement.

When adopting cloud-native development, it is important to be aware of the potential for provider lock-in. This means that designing your architecture with the native tools and services of a specific cloud provider, such as AWS, might not seamlessly transfer to another provider due to the unique, proprietary nature of each platform's offerings. Services across platforms may have different names, and the methods for invoking these services can vary significantly. While cloud-native features offer powerful capabilities tailored to optimize your operations on a specific platform, they can also introduce challenges if you later decide to migrate to a different cloud provider. Carefully consider the balance between leveraging these advanced features and maintaining some level of platform independence.

A cloud-native architecture with a serverless approach can improve scalability, cost efficiency, resilience, and responsiveness compared with a traditional on-premises setup.

Next, let's look at serverless architecture in more detail.

## Building serverless architecture

In a traditional scenario, if you want to develop an application, you need a server on which your desired operating system and required software can be installed. While writing your code, ensure that your server is up and running. During deployment, you need to add more servers to keep up with user demand and implement scaling mechanisms, such as autoscaling, to maintain the desired number of servers to fulfill users' requests. In this situation, much effort goes into infrastructure management and maintenance, which are unrelated to your business problem.

Serverless does not mean that servers disappear. It means you do not provision, patch, scale, or manage the servers that run your code. The cloud provider operates the underlying infrastructure, while you focus on application logic, event handling, security, integration, and cost control.

> **Note:** On AWS, serverless often brings AWS Lambda to mind. Lambda is a **function as a service** (**FaaS**) offering. Amazon API Gateway can place RESTful endpoints in front of Lambda functions to expose them as services. Amazon DynamoDB provides a scalable, serverless **NoSQL** data store, and **Amazon Simple Storage Service** (**Amazon S3**) provides serverless object storage.

Let's take a look at an example of serverless architecture for the delivery of a secure survey with AWS in the following diagram:

![Figure 7.1 – AWS serverless architecture for secure survey delivery](assets/fig_07_01.png)

*Figure 7.1 – AWS serverless architecture for secure survey delivery*

The preceding diagram illustrates the flow of a secure serverless architecture used for a customer survey application hosted on AWS:

1. A customer opens the survey page over HTTPS. Amazon S3 stores the static HTML and client-side scripts. If the site uses an S3 website endpoint, CloudFront is needed to provide HTTPS.
2. Upon completing the survey, the customer submits their responses. This triggers an AJAX call from the client's browser to Amazon API Gateway. API Gateway is configured to expose the necessary endpoints for receiving survey data and is secured to ensure that only authorized calls are processed.
3. The CloudTrail path shown in the figure records API Gateway management activity, such as configuration changes; it does not record each customer survey submission. For a request-level audit trail, enable API Gateway access logging to CloudWatch Logs and record details such as the request ID, time, route, and status without logging survey responses.
4. API Gateway converts the incoming AJAX call into an event that triggers an AWS Lambda function. This serverless function is responsible for processing the survey data, which may include validation, transformation, and the application of business logic specific to the survey's requirements.
5. After processing the data, the Lambda function securely sends the survey results to another Amazon S3 bucket dedicated to storing these submissions. The results are encrypted using server-side encryption, ensuring that the data at rest is protected against unauthorized access.
6. Alongside the encrypted survey results, any nonsensitive metadata (excluding personally identifiable information) is concurrently stored in an Amazon DynamoDB table. This metadata could include timestamps, survey version information, or other contextual data relevant for future queries, reporting, or analytical purposes.

As serverless architecture grows in popularity, you will see more examples throughout this book. The **AWS Serverless Application Model** (**AWS SAM**) provides a simplified syntax for defining serverless functions, events, APIs, configurations, permissions, and databases. Many teams also use infrastructure-as-code tools, such as the AWS Cloud Development Kit, Terraform, or cloud-provider templates, to manage serverless applications consistently across environments.

### Considerations for serverless architecture

When designing a serverless architecture, account for the factors that affect deployment and operation. Serverless works well when an application can be divided into discrete services that scale independently. If the application depends on extensive, tightly connected logic in a single module, a traditional server-based approach may be more appropriate.

Serverless architecture offers many benefits, but you should carefully design for *cold start*s, concurrency limits, execution time limits, dependency sizes, network access, and observability. A cold start can occur when the platform initializes a new execution environment before running your function. You can reduce the impact through smaller packages, efficient initialization, **provisioned concurrency**, and runtime-specific options such as **AWS Lambda SnapStart**, where supported.

Consider a real-time notification system for a social media platform. The system must send notifications to users' devices whenever they receive likes, comments, or new friend requests. The design should address the following considerations:

- **Granular function design**: Break down your application logic into small, discrete functions. Each function should perform a specific task or handle a particular event. This granularity ensures efficient resource usage and better scalability. You might have separate functions for sending likes, comments, and friend requests.
- **Statelessness**: Serverless functions are designed to be stateless. Manage required state externally, such as in a database or storage service, so functions can scale or be replaced without affecting application behavior. Store data such as user preferences and notification history outside local function memory.
- **Event-driven design**: Serverless architecture is well-suited for event-driven applications. Design your functions to trigger in response to specific events, such as user actions or data changes. For instance, when a user receives a new friend request, an event should trigger the corresponding function.
- **Cold starts**: Serverless functions can experience delays when invoked for the first time, a phenomenon known as a "cold start." This could delay the delivery of notifications, so the architecture should be designed to minimize the impact of cold starts, such as by using provisioned concurrency to keep a certain number of function instances warm and ready to handle incoming requests.
- **Scalability**: Serverless platforms automatically scale functions based on demand, allowing the notification system to handle traffic spikes as user activity increases.
- **Performance considerations**: Understand the limitations of serverless platforms, such as execution time limits and memory constraints. Optimize your functions for performance to ensure your notification system remains responsive, even during high-traffic periods.
- **Distributed tracing and monitoring**: Implement distributed tracing and monitoring to gain visibility into the performance of your serverless functions. This will be crucial for identifying bottlenecks and diagnosing issues in the delivery of notifications.
- **Security**: Implement security best practices for serverless applications to avoid unauthorized access to notifications. This includes proper authentication, authorization, and data encryption at rest and in transit.
- **Cost management**: While serverless can be cost-effective, monitor usage and spending. Set budget alerts, analyze spending patterns, and optimize execution time to control costs.
- **Data storage and persistence**: Choose appropriate storage solutions for your data, such as managed databases, object storage, or data warehouses. Ensure data persistence across function invocations. For your notification system, you will store user preferences and notification history in a managed database to ensure data persistence across function invocations.
- **Dependencies**: Be mindful of dependencies in your functions. Including unnecessary libraries or components can increase the size of your deployment package and impact performance. Minimize dependencies to keep the function deployment package small and efficient.
- **Testing and debugging**: Develop effective strategies for testing and debugging your serverless functions. Use local emulators and debugging tools provided by the cloud provider.
- **Leveraging managed services**: Serverless does not mean every component must be a function. Use managed services for other parts of your application architecture, such as databases, queues, and authentication.
- **Compliance and regulations**: Consider any compliance or regulatory requirements that apply to your application, especially when dealing with sensitive data or in industries with strict regulations. Ensure the architecture complies with data protection regulations, especially when handling personal information.

Addressing these considerations helps the notification system scale responsively while controlling cost and infrastructure-management effort.

When developing a serverless or cloud-native architecture, emphasizing *statelessness* is crucial. By designing stateless applications, you reduce the dependency on server-managed session state, which improves scalability and recovery. This is also important for **AI**-enabled applications, where conversation state, retrieved context, and workflow state should be stored in controlled services rather than local server memory. Stateless architecture is key to scaling cloud-native architecture. Let's learn more about it.

## Building stateless and stateful architectural designs

Stateless and stateful describe whether an application depends on information retained between requests. In a stateless application, each request can be processed independently: it carries the necessary context, such as a session token, or the application retrieves that context from a shared store. Any available instance can therefore handle the next request. A stateful application retains information across interactions, so a later request may depend on state held by a particular component, as in a game session or a long-running workflow. Most useful applications contain state even when their web or service tiers are stateless. The design question is therefore not whether the entire application has state, but where each kind of state lives, who owns it, and how it is made available, consistent, secure, and recoverable when an instance or location fails.

When designing a complex application such as an e-commerce website, you need to manage user state to maintain the activity flow, as users may perform a chain of activities such as adding items to the cart, placing an order, selecting a shipping method, and making a payment. Users can access an application through various channels, so they may switch between devices, for example, adding items to the cart on their mobile device and then completing checkout and payment on a laptop. To cater to this situation, you should persist user activity across devices and maintain their state until the transaction is complete. Therefore, your architectural design and application implementation must plan for user session management to fulfill this requirement.

To persist user state and make applications stateless, user session information needs to be stored in persistent storage layers such as NoSQL databases. This user state can be shared between multiple web servers or microservices.

Traditionally, a monolithic application uses a stateful architecture, storing user session information on the server rather than in an external database.

The key distinction between stateless and stateful application designs lies in how they handle session storage. In stateful applications, session information is stored locally on the server, which means it cannot be easily shared with other servers. This setup poses a scalability challenge and is not well-suited to modern microservice architectures, as it requires all subsequent requests from the same user to be routed to the original server that handled the first request. This can significantly restrict the application's ability to scale across multiple servers or instances. On the other hand, stateless designs do not store session data on the server, allowing any server to handle any request, which enhances the application's scalability and flexibility. The choice between adopting a stateless or stateful approach hinges on the application's requirements, specifically how it balances scalability with the need for a continuous, personalized user experience.

### Stateful architecture

In a stateful application, the server handles state information, so once users establish a connection to a particular server, they must remain with that server until the transaction completes. You can put a load balancer in front of the stateful application, but to do that, you have to enable sticky sessions in the load balancer.

**Sticky sessions** are a technique used to ensure that all requests from a particular user session are directed to the same server that handled the initial request. This approach is necessary in stateful applications to maintain session consistency, as it prevents session data from being lost when subsequent requests are routed to different servers. By using sticky sessions, the load balancer deviates from its standard practice of distributing requests evenly among servers, typically done via a round-robin method, and instead routes a user's requests to a specific server where their session information resides. While this method supports session persistence, it introduces challenges, such as the potential for overloading a single server with too many persistent connections. To mitigate this, implementing a session timeout mechanism is essential to ensure that sessions do not indefinitely consume server resources.

A stateful application often scales horizontally less easily because application state persists on a particular server. This approach may work while the user base is small, but a large web application needs efficient horizontal scaling to handle demand and maintain low latency.

### Stateless architecture

Using the stateless method, your design approach should focus on shared session state, as it enables horizontal scaling.

The following diagram shows an architecture that depicts a stateless application for an example web application with AWS:

![Figure 7.2 – Stateless application architecture](assets/fig_07_02.png)

*Figure 7.2 – Stateless application architecture*

The depicted AWS architecture provides a secure, highly available, and scalable environment for a three-tier application across two Availability Zones for fault tolerance. It uses Elastic Load Balancing to distribute traffic across EC2 server clusters, which are dynamically scaled with Auto Scaling to meet changing demand. The database layer, powered by Amazon RDS, includes a read replica for query scaling and a standby instance for failover, ensuring data durability and high availability. Static content is served through Amazon S3 and delivered efficiently via Amazon CloudFront, with AWS Route 53 managing DNS services to optimize user traffic routing. This setup ensures operational resilience, cost-efficiency, and performance optimization for the application. To make applications loosely coupled and scalable, all user sessions are stored persistently in a NoSQL database, such as Amazon DynamoDB.

For the session ID, you can use client-side storage such as cookies. This architecture lets you scale the application horizontally by adding servers without losing user state information. A stateless architecture reduces server-local session management, supports consistency across application modules, and lowers server-side memory use.

Implementing a stateless architecture can require additional database components for storing user sessions and a layer that retrieves the correct session across servers. With this design, you can provide a consistent user experience. You can build the application with microservices and REST design patterns, deploy services in containers, and use authentication and authorization to connect users to the server.

In the following sections, you will learn more about microservices and REST design patterns. Because access to user session information across multiple web servers relies on a single data storage location, you must ensure the data store's performance does not become a bottleneck.

## Creating a microservice architecture

In cloud-native architecture, microservices play a vital role in breaking down extensive features into smaller, manageable chunks that can scale independently. This approach allows specific components to be scaled up or down as needed without affecting the entire system. By using microservices, a system is designed to be *fault-tolerant*, meaning it is constructed with potential failures in mind, allowing for the graceful degradation of application availability and preventing widespread system failures.

One advantage of microservices is that each service has a smaller code surface to maintain. Microservices should remain independent: include their required prerequisites and limit dependencies on other application modules to support loose coupling.

The other overarching concept of microservices is bounded contexts, which are the blocks that combine to make a single business domain. A business domain could be retail, car manufacturing, bookselling, or social network interactions involving a complete business process. An individual microservice defines boundaries within which all the details are encapsulated. For example, let's consider an e-commerce platform. In such a system, you would have several microservices handling different aspects of the business. Here are a few bounded contexts within this platform:

- **User account context**: This microservice handles all user account operations, including registration, profile management, login, and authentication. Its boundary encompasses user information and the operations that can be performed on this data, such as updating a profile or resetting a password. No other microservice will manage these operations.
- **Product catalog context**: This microservice manages product listings, categories, and product details. It operates independently of the user account context, focusing solely on the products, their organization, and their presentation to the user.
- **Order processing context**: This microservice handles checkout, order tracking, and payment processing. It uses information from the product catalog context (such as product IDs and prices) and the user account context (such as customer details) to fulfill its functions, while maintaining separate operations, such as updating order status or processing returns.

Each bounded context is a self-contained system with its own domain logic and database, communicating with others via well-defined APIs. These boundaries allow each microservice to be developed, deployed, scaled, and updated independently, making the overall system more resilient and adaptable to change.

By defining these boundaries, the e-commerce platform can ensure that changes in one context, such as adding new payment methods in the order processing context, do not affect the user account or product catalog contexts, leading to a more maintainable and scalable system.

Scaling each service is essential when dealing with large-scale application access, where different workloads have varying scaling demands.

Let's learn about some best practices for designing a microservice architecture:

- **Create a separate data store**: Adopting a separate data store for each microservice allows the individual team to choose the best database for their service. For example, the website traffic team can use a scalable NoSQL database to store semi-structured data. The team handling order services can use a relational database to ensure data integrity and transaction consistency. This also helps achieve loose coupling, where changes in one database do not affect other services.
- **Keep servers stateless**: As you learned in the previous section, *Building stateless and stateful architecture designs*, keeping your server stateless helps in scaling. Servers should be able to be taken down and replaced easily, with minimal or no need to store state on the servers.
- **Create a separate build**: Creating a separate build for each microservice makes it easier for the development team to introduce changes and improve the agility of new feature releases. This helps ensure that the development team builds only the code required for a particular microservice and does not impact other services.
- **Deploy in a container**: Deploying in a container gives you the tool to deploy everything in the same standard way. Using containers, you can choose to deploy all microservices in the same way, regardless of their nature. You can use serverless container deployment services such as Amazon Fargate to manage your containers without worrying about infrastructure.
- **Go serverless**: Try using a serverless platform or a function with service capabilities, such as AWS Lambda, when your microservices are simple enough. Serverless architecture helps you to avoid infrastructure management overhead.
- **Blue-green deployment**: For application deployment, the best approach is to create a copy of the production environment. Deploy the new feature and route a small percentage of user traffic to ensure it is working as expected in the new environment. After that, increase the traffic in the new environment until the entire user base can see the new feature. You will learn more about blue-green deployment in *Chapter 14*, *DevOps and Solution Architecture Framework*.
- **Monitor your environment**: Monitoring helps teams detect degradation and respond through rerouting, scaling, or managed failover. Services should publish health status to the monitoring layer through suitable integrations or a monitoring **API**.

While microservice architectures have various advantages, a modular approach entails the overhead of managing additional infrastructure. You must carefully choose the tools to help you manage and scale multiple modules in parallel. When designing a microservice architecture, use serverless platforms wherever possible to mitigate infrastructure and operational overhead. Let's look at a microservice-based example architecture for a real-time voting application.

The following diagram shows a design that uses microservices for a live voting app. This app works by using small, separate services that handle and count user votes. When someone votes using their mobile device, the app records each vote and then saves all these votes together in a NoSQL database, Amazon DynamoDB.

There is application logic in the AWS Lambda function, which aggregates all of the voting data cast by users for their favorite actor and returns the final results:

![Figure 7.3 – Microservice-based real-time voting application architecture on AWS](assets/fig_07_03.png)

*Figure 7.3 – Microservice-based real-time voting application architecture on AWS*

In the preceding architecture, the following things are happening:

1. Users text a vote to a phone number or a short code provided by a third party, such as **Twilio**.
2. The third party is configured to send the message content to an endpoint created by Amazon API Gateway, which then forwards the response to a function built in AWS Lambda.
3. This function extracts the vote from the message content and writes the result and any metadata to a table in Amazon DynamoDB.
4. This table has **DynamoDB Streams** enabled, which tracks changes to your tables on a rolling basis.
5. After the update, DynamoDB Streams notifies a second AWS Lambda function with the application logic to aggregate the votes (every second) and write them back to another DynamoDB table. The second table stores only the sum of votes for each category.
6. A dashboard that displays a summary of votes is created using **HTML** and JavaScript and hosted as a static website on Amazon S3. This page uses the AWS JavaScript **SDK** to query the aggregate Amazon DynamoDB table and display the voting results in real time.
7. Finally, Amazon Route 53 is a DNS provider that can be used to create a hosted zone pointing to a custom domain name for an Amazon S3 bucket. This allows you to host static websites in S3 buckets in a cost-effective serverless manner.

This architecture is both microservice-based and serverless. Microservices divide the application into small, independent components that teams can iterate on separately, which can reduce the size and risk of individual changes.

Coordinating across multiple services becomes critical if your system is distributed using microservices. Let's learn how to orchestrate multiple microservices next.

### Saga pattern

The Saga pattern provides an alternative to a distributed transaction when a business process spans services that own their own data. Traditional **two-phase commit** (**2PC**) coordinates a prepare phase followed by a commit or abort decision. It can work for short transactions when all participants support it, but waiting for that decision can hold locks and other resources, making it a poor fit for long-running workflows. A saga instead breaks an order or booking process into local transactions. Each service commits its change and triggers the next step. If a later step fails, the workflow can retry or perform a compensating action, such as releasing a reservation or issuing a refund. The services reach a consistent business outcome over time, but intermediate states may be visible, and compensation is not an exact rollback.

In systems where multiple services complete one operation, such as processing an order or booking a flight, the Saga pattern coordinates the steps and compensates completed work when a later step fails.

Here is how the Saga pattern works:

- **Decomposition**: The operation that needs to be performed is broken down into smaller, isolated steps or transactions. Each step corresponds to an action performed by a specific microservice.
- **Compensation actions**: For every step, a corresponding compensation action is defined. If a step fails or an error occurs, the compensation action is executed to reverse the effects of the previous steps. This brings the system back to a consistent state.
- **Coordinator**: A coordinator is responsible for orchestrating the sequence of steps and their corresponding compensation actions. It initiates the saga, monitors its progress, and ensures that all steps are completed or the necessary compensation actions are taken.
- **Local transactions**: Each step and its compensation action are encapsulated within a local transaction within their respective microservices. This allows for atomic operations within each microservice.
- **Eventual consistency**: The Saga pattern embraces eventual consistency, meaning that even if a failure occurs, the system will eventually reach a consistent state by either completing the operation successfully or rolling back to a consistent state.

Imagine an e-commerce application where a customer places an order. The Saga pattern could be used to handle the entire order processing flow:

1. **Initiation**: The order service starts a new saga to process the order.
2. **Steps**: The saga involves multiple steps performed by different microservices: checking product availability, charging the customer, updating inventory, and notifying the customer, for example.
3. **Compensation actions**: For example, if the item is out of stock, refund or release the payment authorization, release any inventory reservation, and notify the customer.
4. **Coordinator**: A coordinator oversees the saga, ensuring that each step is successfully executed or compensated. For example, steps flow from checking product availability to placing an order, charging the customer, and fulfilling the order for delivery.
5. **Eventual consistency**: If a step fails at any point (for example, if charging the customer fails), compensation actions are triggered to restore the system to a consistent state.

Each service involved in the Saga produces and listens for events, as shown in the following diagram:

![Figure 7.4 – Saga pattern sequence for an e-commerce application](assets/fig_07_04.png)

*Figure 7.4 – Saga pattern sequence for an e-commerce application*

As depicted in the preceding diagram, when a service completes its part of the transaction, it produces an event that triggers the next service in the saga. For example:

1. The **Order Service** receives a request to create an order.
2. The **Order Service** starts the saga by creating the order in a pending state and publishes an `OrderCreated` event.
3. The **Payment Service** listens for the `OrderCreated` event, processes the payment, and publishes a `PaymentProcessed` event.
4. The **Stock Service** listens for the `PaymentProcessed` event, verifies that the items are in stock, reserves the stock, and publishes a `StockReserved` event.
5. The **Shipping Service** listens for the `StockReserved` event, schedules the delivery, and publishes a `ShipmentScheduled` event.
6. The **Order Service** listens for the `ShipmentScheduled` event and updates the order to a **completed** state.

If any of the services fail to complete their part of the transaction, they publish a compensating event to trigger the rollback of previous steps. For example, if the **Stock Service** finds out there is insufficient stock, it could publish a `StockInsufficient` event. The **Payment Service** would listen for this event and initiate a refund. The **Order Service** would listen for the `StockInsufficient` event and update the order to a **failed** state.

The Saga pattern is a design solution that addresses the challenge of data consistency in distributed systems, particularly when working with microservices. Instead of relying on a single, large-scale transaction to ensure data consistency across different services, the Saga pattern breaks the transaction into a series of local transactions for each service. Each local transaction updates the database and publishes an event or message indicating whether the transaction succeeded or failed. However, the Saga pattern introduces the concept of eventual consistency, meaning the system's state will become consistent over time, not necessarily immediately. Additionally, implementing the Saga pattern can be complex because it requires handling failure scenarios and ensuring that compensating transactions correctly undo previous operations. This often involves intricate coordination and robust messaging systems to manage the asynchronous communication between services.

The Saga pattern breaks complex operations into manageable steps and uses compensation to handle failures while maintaining eventual consistency. It requires careful coordination across failure scenarios. When multiple microservices must process information in parallel and consolidate the results, the fan**-**out/fan-in pattern can help.

### Fan-out/fan-in pattern

The **fan-out/fan-in pattern** is a design pattern commonly used in distributed systems to process requests efficiently and aggregate data from multiple sources. It is beneficial for scenarios where data must be collected, processed, and consolidated from various input streams or sources. The pattern gets its name from how data fans out from multiple sources and then fans back in for aggregation.

Consider a real-time analytics system for a social media platform. The fan-out/fan-in pattern can be applied to collect and process data from various user activities. Let's see how the fan-out/fan-in pattern works:

- **Fan-out phase**: In this phase, data is collected from multiple sources, including microservices, APIs, and data streams. Each source sends its data to a separate processing component. User posts, comments, likes, shares, and followers generate real-time data streams. The processing component for each source operates independently and simultaneously. This enables efficient parallel processing, reducing the time required to gather data from various sources. Each activity type has a dedicated processing component that calculates statistics such as engagement rates, popular content, and trending topics.
- **Fan-in phase**: Once individual processing is complete, the results from each processing component are aggregated or combined, in this case to calculate overall platform engagement metrics. This aggregation can involve calculations, summarizations, or any other operations needed to produce the final result. The aggregated data generates the desired outcome or final report. This could be a single report, a summarized analysis, or any other form of consolidated data. In our example, this is presented to administrators as a dashboard displaying real-time engagement insights.

In this example, the fan-out/fan-in pattern enables the analytics system to efficiently process and consolidate data from multiple user activities, providing administrators with real-time insights into platform engagement.

#### Benefits of the fan-out/fan-in pattern

The fan-out/fan-in pattern supports parallel processing in distributed systems. Its main benefits are as follows:

- **Parallelism**: The pattern leverages parallel processing to enable faster data collection and aggregation across multiple sources.
- **Efficiency**: Instead of processing data sequentially from each source, the pattern optimizes processing time by working on multiple sources concurrently.
- **Scalability**: Each source can be processed independently, enabling the system to scale efficiently as the number of sources increases.
- **Modularity**: The pattern encourages modular design by separating the data collection (fan-out) phase from the aggregation (fan-in) phase. This makes it easier to maintain and extend the system.

The fan-out/fan-in pattern, while beneficial for parallel processing and enhancing efficiency in distributed systems, introduces specific challenges that must be navigated carefully. Implementing this pattern adds complexity due to the need for meticulous coordination between the numerous parallel tasks it initiates and their subsequent aggregation. Error handling becomes more intricate, as the system must account for potential failures in any fan-out task and ensure robust recovery mechanisms to maintain data consistency.

Let's use an example: a travel website can request flight offers from several airlines at once. If one airline does not respond in time, showing the available offers can still help a customer, provided the page clearly says the results are incomplete. A payment total or regulatory report has a different requirement: missing results could make the answer wrong, so the workflow should retry or fail rather than return a partial total. The business requirement determines whether a partial response is useful or unacceptable.

This pattern can also be resource-intensive, as it may require significant computational power to manage parallel processes, potentially leading to higher operational costs and necessitating advanced scaling strategies. Moreover, the aggregation stage can become a bottleneck, particularly when processing large volumes of data, which may delay the overall data processing timeline. Additionally, the system might only achieve eventual consistency, posing challenges for applications that require real-time processing. Finally, the distributed nature of this pattern complicates debugging and monitoring, requiring comprehensive tools to ensure visibility across all tasks. Despite these challenges, with careful design and management, the fan-out/fan-in pattern remains a potent strategy for improving data processing efficiency in distributed architectures.

Use the fan-out/fan-in pattern when independent work can run in parallel and the results can be aggregated without creating an unacceptable bottleneck.

Increasing the number of microservices requires careful orchestration, which is where the service mesh comes into the picture. Let's learn more about it.

### Service mesh pattern

As microservices grow across teams and environments, managing service-to-service communication, security, traffic routing, retries, and observability becomes more difficult. A service mesh can help by moving some of these cross-cutting network concerns out of application code and into a dedicated infrastructure layer.

You can think of a service mesh as a consistent communication layer between services. Instead of every team implementing its own retry rules, TLS configuration, traffic policy, and telemetry logic, the service mesh provides a standard way to manage these concerns across the application.

A service mesh is an infrastructure layer that manages communication between services in a cloud application. It standardizes traffic management, security, and telemetry so application teams can focus on service logic. Its primary features include:

- **Traffic management**: Service meshes provide detailed control over traffic behavior with rich routing rules, retries, failovers, and fault injection.
- **Observability**: They provide deep insights into your applications through visualizations, tracing, monitoring, and logging of traffic between services.
- **Security**: Service meshes offer automated **mutual TLS** (**mTLS**) encryption for traffic between your services.
- **Policy enforcement**: They allow you to define and enforce policies consistently across all your services, regardless of where they run.
- **Resilience**: Service meshes enable advanced load balancing, timeouts, and retries, helping you create more resilient applications.

A popular way to implement a service mesh is by using **sidecar proxies**. Each service instance in a microservices application is paired with a sidecar proxy, which handles all network communication to and from the service. All these proxies are networked into a mesh, hence the name "service mesh."

Service mesh implementations vary in scope, operational model, and platform support. Common options include:

- **Istio**: This comprehensive service mesh solution provides a robust way to control service-to-service communication within a microservice architecture. It allows developers to define detailed routing rules and policies, implement resilience patterns such as retries and circuit breakers, and gather insights into application traffic flows. Istio's ability to enforce policies and collect metrics helps secure and monitor communication between services, thereby enhancing network reliability and performance.
- **Linkerd**: Known for its focus on simplicity and performance, Linkerd is an open-source service mesh that provides critical features such as service discovery, routing, failure handling, and visibility to modern application infrastructures. It is designed to be lightweight and easy to install, with a minimal footprint, making it an attractive choice for teams looking to adopt service mesh technology without significant overhead.
- **AWS App Mesh**: A managed service mesh for controlling communication across AWS services. AWS App Mesh reached its announced end-of-support date on September 30, 2026. Do not use it for new designs; migrate any remaining dependency to a supported alternative.
- **Consul Connect**: Part of HashiCorp Consul, Consul Connect focuses on securing service-to-service communication with automatic TLS encryption and identity-based authorization. It is built to be platform-agnostic, providing a consistent, unified method of securing and configuring communication across services, regardless of the underlying platform. With its emphasis on security, Consul Connect ensures that only authorized services can communicate with each other, thereby reducing the risk of internal threats.

A service mesh can improve service-to-service communication, security, and observability, but it also adds components that teams must operate and monitor. Before adopting one, compare these benefits with the performance cost, operational skills, and maintenance effort the application requires.

Let's consider an e-commerce checkout flow. To make a purchase, a customer browses the product catalog and places an order. The order service needs to call the cart service, which calls the inventory service to reserve stock. In a simple design, these services can call each other directly. However, as the number of services grows, direct service-to-service communication becomes harder to secure, monitor, and control.

The following diagram illustrates a service mesh infrastructure using an e-commerce checkout example.

![Figure 7.5 – Legacy e-commerce service mesh pattern using AWS App Mesh](assets/fig_07_05.png)

*Figure 7.5 – Legacy e-commerce service mesh pattern using AWS App Mesh*

As shown in the preceding legacy App Mesh diagram, **Amazon Fargate** operates as a serverless engine for container computing, compatible with **Amazon Elastic Container Service** (**ECS**) and **Amazon Elastic Kubernetes Service** (**EKS**). If you maintain an existing App Mesh-based design, you should plan for the announced end of support and evaluate a migration path. The following steps describe the pattern conceptually:

1. **Create Fargate services**: Define each microservice (User, Order, Payment, Product Catalog, and Authentication) as an Amazon Fargate service on EKS with the required task definitions.
2. **Set up the service communication layer**: For existing App Mesh-based workloads, create a mesh that acts as the logical boundary for service traffic. For new workloads, evaluate current AWS and Kubernetes-native options before selecting the service communication layer.
3. **Define service identities and traffic targets**: In App Mesh, this is done through virtual nodes. In other platforms, the same concept may be implemented through services, routes, listeners, gateways, or service discovery configuration.
4. **Create routing rules**: Define routing behavior to control how traffic flows between service versions, environments, or deployment stages.
5. **Configure service discovery**: Ensure each service can discover and communicate with the correct target service via the selected platform.
6. **Deploy the communication component**: Some service meshes use sidecar proxies such as Envoy. Other newer approaches may use proxyless or infrastructure-managed communication. Choose the model that fits your operational and performance needs.
7. **Monitor and log**: Use AWS CloudWatch and AWS X-Ray to track traffic flowing through the mesh.

For new AWS designs, evaluate current options such as Amazon ECS Service Connect, Amazon VPC Lattice, Kubernetes-native service mesh options such as Istio or Linkerd, and platform-specific networking features. The right choice depends on your runtime platform, operational skills, security requirements, and migration timeline.

A service mesh can improve service-to-service communication, security, and observability when its operational cost is justified. The next section examines how reactive architecture supports recovery and responsiveness in large-scale systems.

## Reactive architecture

Because cloud-native architectures can have many moving parts due to multiple microservices and small modules, they need to be protected against failure. *Reactive architecture* is a design approach for building software that can efficiently handle changes and stay responsive under various conditions. It benefits large-scale and distributed systems that must maintain high availability and responsiveness, even in the face of failures or high demand.

The principles of reactive architecture are based on the Reactive Manifesto, a document that outlines the core traits of reactive systems: responsive, resilient, elastic, and message-driven. See the Reactive Manifesto website.

- **Responsive**: Reactive systems prioritize responsiveness, ensuring they respond to user requests promptly regardless of the system's load or state.
- **Resilient**: Reactive systems are designed to handle failures gracefully. They can recover quickly and operate, even when some components fail.
- **Elastic**: Reactive systems can scale up or down based on demand, efficiently utilizing resources and maintaining responsiveness under varying workloads.
- **Message-driven**: In reactive systems, components communicate using messages that are passed asynchronously. This approach allows for components to be loosely connected, independently isolated, and accessible from different locations.

The reactive architecture style leans heavily on microservices, which segment functionality into smaller, independently scalable services to improve scalability, maintainability, and faster deployment cycles. Communication within reactive systems is event-driven, meaning components interact through asynchronous events, leading to more efficient resource use and better system performance.

To manage data, reactive architectures adopt a decentralized approach, in which each microservice manages its own data, minimizing dependencies and contention over shared resources. This not only bolsters the system's resilience but also its ability to recover swiftly from failures. Isolation and autonomy are central to reactive systems, ensuring that components can fail independently without impacting the overall system's availability, thus enhancing fault tolerance.

Scalability is achieved through horizontal scaling, where the system can grow to accommodate increased load by adding more service instances rather than upgrading the capacity of existing ones.

Additionally, reactive architectures implement resilience patterns such as circuit breakers, timeouts, and retries. These mechanisms help manage and recover from failures, preventing issues in one component from cascading into system-wide disruptions. Together, these principles facilitate the creation of systems that are more responsive to user demands, resilient to failures, and capable of graceful degradation under load.

Reactive architecture benefits large-scale, distributed systems that need to handle varying workloads, recover quickly from failures, and provide a responsive user experience.

Imagine an online gaming platform with thousands of players simultaneously interacting in virtual worlds. Reactive architecture can help the platform remain responsive as load and failures change:

- **Responsive**: The system quickly responds to players' actions, allowing characters to move, cast spells, and interact with objects in real time.
- **Resilient**: If a server crashes due to a technical glitch, the architecture automatically redistributes the load to healthy servers, ensuring uninterrupted gameplay for other players.
- **Elastic**: As more players join the game during peak hours, the architecture dynamically scales out by allocating additional server resources to handle the increased load. When player numbers decrease, surplus resources are released to save costs.
- **Message-driven**: Player actions, such as casting spells or trading items, are communicated through messages. This asynchronous communication minimizes bottlenecks and ensures smooth gameplay despite many concurrent actions.

To implement the reactive architecture, you can take the following steps:

- Design components to communicate asynchronously using message queues. This prevents blocking and enhances responsiveness.
- Implement the Actor model, in which components (actors) communicate via messages. Each actor processes messages sequentially, avoiding concurrency issues.
- Integrate resilience patterns such as Circuit Breaker and **Bulkhead** to handle failures and prevent cascading errors. You learned about these patterns in *Chapter 6*, *Solution Architecture Design Patterns*.
- Utilize auto-scaling mechanisms to allocate resources based on load dynamically. Cloud platforms such as AWS provide tools for this purpose.
- Leverage reactive libraries or frameworks such as Akka, Spring WebFlux, or ReactiveX, which offer abstractions for building reactive systems.

Let's explore how to implement a reactive architecture using AWS services for an ad-tracking use case. The following diagram demonstrates a reactive architecture for an ad tech company:

![Figure 7.6 – Reference architecture for an ad-tracking application](assets/fig_07_06.png)

*Figure 7.6 – Reference architecture for an ad-tracking application*

The architecture depicted in the preceding diagram demonstrates an ad-tracking application that uses AWS for both real-time and batch processing.

In this architecture, when a user views or clicks an ad, the application load balancer forwards the request to the appropriate service. The application processes each request independently without writing immediately to a database. Instead, Amazon Kinesis Data Streams collects the events, and an AWS Lambda function records them in an Amazon DynamoDB table. Kinesis Data Streams is a scalable, durable service for collecting and processing streaming data; here, it buffers events during traffic spikes.

To optimize access speed to essential data, Amazon ElastiCache for Redis acts as the primary cache. Core data updates are synchronized through a message-passing architecture, using event streams to capture and communicate changes from all contributing systems. This arrangement allows the handling of varying request volumes, with Lambda functions processing stream data and refreshing the primary cache to ensure system integrity and performance.

Together, these AWS services support the responsiveness, resilience, elasticity, and message-driven communication of a reactive system. Message queues are an important part of this loose coupling, so the next section examines queue-based patterns.

## Building queue-based architecture

In the previous sections, you learned about microservice design with REST APIs. A synchronous request-response call requires the client to wait for the downstream service. If that service is unavailable, the request can fail unless the system implements suitable retry or recovery behavior.

A **queue-based architecture** places message queues between services so work can remain available while a consumer is unavailable. This provides asynchronous communication and loose coupling: after the consumer recovers, it can resume processing retained messages. The following terms describe the main components:

- **Message**: A message has two parts – the header and the body. The header contains metadata about the message, while the body contains the actual message.
- **Queue**: The queue holds messages for later use.
- **Producer**: A service that produces and publishes a message to the queue.
- **Consumer**: A service that consumes and utilizes the message.
- **Message broker**: This helps gather, route, and distribute messages between producers and consumers.

Let's explore some typical queue-based architecture patterns to understand how they work.

### Queuing chain pattern

A **queuing chain pattern** is used when sequential processing needs to run on multiple linked systems. Let's understand the queuing chain pattern using the example of an image-processing application. In an image-processing pipeline, the sequential operations of capturing the image and storing it on a server, running a job to create different-resolution copies of the image, watermarking the image, and generating thumbnails are tightly linked. A failure in one part can disrupt the entire operation.

You can use queues between various systems and jobs to remove a single point of failure and design true, loosely coupled systems. The queuing chain pattern helps you link different systems and increases the number of servers that can process messages in parallel. You can configure auto-scaling to terminate excess servers when there are no images to process.

The following diagram shows the queuing chain pattern architecture for an image-processing application. Here, the queue provided by AWS is called Amazon **Simple Queue Service** (**SQS**):

![Figure 7.7 – Queuing chain pattern architecture](assets/fig_07_07.png)

*Figure 7.7 – Queuing chain pattern architecture*

The preceding architecture has the following steps:

1. When the raw image is uploaded to the server, the application must watermark all images with the company's logo. A fleet of Amazon **EC2** (**Elastic Compute Cloud**) servers runs batch jobs to watermark all images and push the processed images into the Amazon SQS queue.
2. The second fleet of Amazon EC2 servers pulls the watermarked images from the Amazon SQS queue.
3. The second fleet of EC2 workers processes the image and creates variations with different resolutions.
4. After encoding the images, the EC2 workers push the message into another Amazon SQS queue for thumbnail creation.
5. As the image is processed, the job deletes the message from the previous queue to make space.
6. The final fleet of EC2 servers receives encoded messages from the queue and creates thumbnails along with copyright information.

The benefits of this architecture are as follows:

- You can use loosely coupled asynchronous processing to return responses quickly without waiting for another service acknowledgment.
- You can structure the system by loosely coupling Amazon EC2 instances or containers using Amazon SQS.
- A message in the queue service remains intact even if there is a failure with the Amazon EC2 instance. This is crucial for maintaining data integrity and system robustness, as it ensures that processing can resume once the server is back online. This design creates a resilient system that can withstand and recover from server failures without losing critical data.

You may get fluctuations in application demand that can cause unexpected message loads. Automating your workload using the queuing chain pattern will help you handle any fluctuations. Let's learn more about using the **job observer pattern** to handle sudden workload fluctuations.

### Job observer pattern

Queuing chain patterns help you design a loosely coupled architecture, but how will you handle workload spikes? In the case of request fluctuation, you need to adjust your processing power based on user demand, which the job observer pattern can address.

In the job observer pattern, you can create an auto-scaling group based on the number of messages in the queue to process. The job observer pattern helps you to maintain performance by increasing or decreasing the number of server instances used in job processing.

The following diagram depicts the job observer pattern:

![Figure 7.8 – Job observer pattern architecture](assets/fig_07_08.png)

*Figure 7.8 – Job observer pattern architecture*

In the preceding architecture, the first fleet of Amazon EC2 servers, which are virtual servers on AWS, is on the left-hand side, running batch jobs and enqueuing messages, such as image metadata. The second fleet of EC2 servers on the right-hand side is consuming and processing those messages, for example, image encoding. As the message reaches a certain threshold, Amazon CloudWatch triggers auto-scaling to add servers to the consumer fleet to speed up job processing. Auto-scaling also removes additional servers when the queue depth goes below the threshold.

The job observer pattern computes scale with job size, providing efficiency and cost savings. The job observer pattern architecture allows the job to be completed quickly. The process is resilient, which means job processing does not stop if a server fails.

While queue-based architecture provides loose coupling, it works mainly on the asynchronous pull method, where the consumer can pull messages from the queue when they are available.

In cloud-native architecture, it often helps to build smaller, independent steps between various components, with one event triggering other events. To implement this, let's learn more about the Pipes-and-Filters architecture in the next section.

## Pipes-and-filters architecture

**Pipes-and-Filters architecture** is a software design pattern that divides complex tasks into a sequence of smaller, independent processing steps or stages. Each stage performs a specific operation on the input data and passes the transformed data to the next stage through a "pipe." The stages are called "filters," and the connectors are called "pipes." Let's take a closer look at the primary components of this architecture:

- **Filters**: These processing units perform specific operations on the data. Filters read input data, process it, and produce output data. Each filter works independently and can be implemented and tested separately.
- **Pipes**: Pipes are the connectors that transport data between filters. They can be simple data streams or more complex mechanisms, such as message queues, that provide buffering, synchronization, and data format conversion.

The primary advantage of this architectural pattern is its robustness, which promotes separation of concerns and modularity, making it easier to understand, modify, and maintain complex systems. It is favored for its reusability, composability, sequential processing, and scalability. Individual filters, which perform discrete processing tasks, can be reused across various applications, ensuring consistency and reducing development time. The composability of these filters allows for the construction of complex processing chains that can be easily modified by rearranging the filters as needed. Data flows through the pipeline in a clear, sequential manner, allowing each filter to transform it step by step, simplifying understanding and system maintenance. Moreover, this pattern supports scalability as filters can run in parallel and be distributed across multiple computational nodes, enabling the system to handle increasing workloads effectively.

Let's understand this by taking an example. Imagine a text-processing pipeline that reads a text file, removes stop words, performs stemming (reducing words to their root forms), and counts the occurrences of each word. This can be implemented using the Pipes-and-Filters architecture:

1. **Filter 1 – Read File**: Reads the text file and outputs lines of text.
2. **Filter 2 – Tokenize**: Splits lines into individual words.
3. **Filter 3 – Remove Stop Words**: Removes common words such as "and," "the," "is," and so on.
4. **Filter 4 – Stemming**: Reduces words to their root form (such as "walking" to "walk").
5. **Filter 5 – Count Words**: Counts the occurrences of each word.

The filters are connected with pipes that transport data between them. The pipeline reads the text file, processes it step by step, and outputs the word frequencies.

The pipes-and-filters pattern supports modular, extensible systems by dividing a complex task into smaller, independent filters connected by pipes.

Next, let's **examine event-driven architecture** (**EDA**), in which events such as user actions or messages determine the program's flow. Independent components process these events asynchronously, allowing the system to respond to changes in workload.

## Creating event-driven architecture

When EDA is used in a cloud-native architecture, components can react to data and events as they occur. Cloud resources can scale with variable event loads, while asynchronous processing helps services remain decoupled.

EDA helps you chain events to complete a workflow. For example, completing an online payment can trigger invoice generation and an email confirmation. Message queues often coordinate these tasks, and EDA can also use publisher/subscriber or event-stream models.

### Publisher/subscriber model

In the **publisher**/**subscriber** (**pub**/**sub**) model, when an event is published, a notification is sent to all subscribers, and each subscriber can take the necessary action based on their data-processing requirements.

Let's look at an example of a photo studio application that enriches a photo with various filters and sends a notification to the user. The following architecture depicts this pub/sub model:

![Figure 7.9 – Pub/sub event-driven architecture for a photo studio application](assets/fig_07_09.png)

*Figure 7.9 – Pub/sub event-driven architecture for a photo studio application*

In the preceding diagram, you will notice the following things:

1. The user first uploads the picture to an Amazon S3 bucket using a web/mobile application.
2. The Amazon S3 bucket then sends a notification to Amazon SNS.

Amazon SNS is a message topic with the following subscribers:

- Here, the first subscriber is using the email service, and as soon as the photo upload is complete, an email is sent to the user.
- The second subscriber uses an Amazon SQS queue that receives messages from the Amazon SNS topic and applies various filters in AWS Lambda code to improve image quality.
- The third subscriber uses the AWS Lambda function directly, which creates the image thumbnail.

In this architecture, Amazon S3 serves as the producer, publishing messages to the SNS topic that multiple subscribers consume. Additionally, as soon as the message arrives at SQS, it triggers an event that the Lambda function uses to process images.

### Event stream model

In the **event stream model**, the consumer can read the continuous flow of events from the producer. For example, you can use the event stream to capture the continuous flow of a clickstream log and also send an alert if there are any anomalies detected, as shown in the following architecture diagram:

![Figure 7.10 – Event stream architecture for clickstream analysis](assets/fig_07_10.png)

*Figure 7.10 – Event stream architecture for clickstream analysis*

Amazon Kinesis is a service used to ingest, process, and store continuous streaming data. In the preceding diagram, various customers clicking on e-commerce applications from web and mobile applications produce a stream of click events.

These clickstreams are sent to analytics applications using Amazon API Gateway for real-time analytics. In this analytics application, Amazon Managed Service for Apache Flink, formerly called Amazon Kinesis Data Analytics, calculates conversion rates over a certain period, for example, the number of people who purchased in the last five minutes. After aggregating data in real time, the service sends the results to Amazon Data Firehose, which stores data files in Amazon S3 for further processing as needed.

A Lambda function reads from the event stream and starts examining the data for anomalies. As anomalies in conversion rates are detected, the AWS Lambda function sends an email notification to the campaign team. In this architecture, the event stream runs continuously, and AWS Lambda reads from it for a specific event.

In EDA, producers and consumers operate independently, with events acting as the communication medium. This decoupling means that producers can send events without knowing which consumers will process them, and consumers can listen for events they are interested in without knowing who produced them. This leads to a flexible, extensible system in which new consumers can be added to process events without modifying existing producers, facilitating scalability and adaptability. However, EDA also presents some challenges that need to be addressed:

- **Avoiding duplicate processing**: In distributed systems, the same event may be delivered multiple times due to network retries or service outages. Implementing idempotency in event consumers ensures that processing an event multiple times does not cause incorrect behavior or data inconsistencies.
- **Error message handling**: An EDA must have a mechanism to handle errors effectively. This can include dead-letter queues, where events that cannot be processed are stored for later inspection or retries, and error-handling logic within consumers to manage exceptions without disrupting the entire system.
- **Event ordering**: Ensuring that events are processed in the correct order can be critical. This might involve sequencing patterns or using **event sourcing** to maintain the order of events for each entity.
- **Event tracking and monitoring**: As the system scales, tracking the flow of events and monitoring the system's health become essential. Implementing proper logging, tracing, and alerting mechanisms ensures visibility into the system's operation and quick diagnosis of issues.
- **Event schema management**: As systems evolve, event schemas may change. Managing these changes without disrupting the system requires a schema registry and an enabling versioning strategy that allows consumers to distinguish among different versions of an event.

While EDA fosters a highly scalable and extendable cloud-native architecture, it requires detailed design and operational considerations to ensure the system is resilient, consistent, and maintainable. AWS has renamed some Kinesis services while keeping the core streaming capabilities available. Amazon Kinesis Data Firehose is now Amazon Data Firehose, and Amazon Kinesis Data Analytics is now Amazon Managed Service for Apache Flink.

Modularity should extend across architectural layers. The next section examines how the BFF pattern applies this idea to frontend-specific backends.

## Backend for frontend pattern

The BFF pattern is a cloud-native architectural approach that tailors backend services to each specific type of frontend application. BFF is a design pattern that emerged as a response to the growing complexity of modern web and mobile applications. It involves creating separate backend services tailored to each frontend or user experience. By doing so, BFF aims to simplify frontend development and optimize backend responses according to each frontend's unique requirements.

Here is an overview of the key aspects of the BFF pattern:

- **Tailored APIs**: Each frontend (such as web, mobile, or smart TV) has its own backend service (**BFF**) tailored to its specific needs. BFFs provide APIs that deliver only the data the frontend requires in a suitable format. This approach reduces the need for data transformation on the frontend and results in optimized API responses.
- **Simplified frontend development**: Frontend developers can work closely with the BFF, enabling better collaboration and faster development cycles. BFFs can be written in the same language as the frontend, making it easier for frontend developers to understand and modify the backend.
- **Delegated complexity**: BFFs can handle tasks that would otherwise burden the frontend, such as authentication, data aggregation, and error handling. This delegation of complexity reduces the frontend's workload and leads to a smoother user experience.
- **Independent evolution**: Each BFF can evolve independently, making it easier to roll out updates and features for specific frontends without affecting others. BFFs act as adapters between frontends and core backend services, minimizing the impact of changes in either layer.

Let's consider an e-commerce application with web, mobile, and smart TV frontends:

- **Web BFF**: Provides product details, user reviews, and recommendations for the web frontend. Aggregates data from multiple backend services, such as product information, user profiles, and recommendation engines. Transforms the data into a format suitable for web display.
- **Mobile BFF**: Offers a simplified product view, user reviews, and recommendations optimized for mobile devices. Handles tasks such as image resizing to fit smaller screens. Aggregates data and adapts it for the mobile frontend's specific needs.
- **Smart TV BFF**: Delivers product information, user reviews, and recommendations tailored for smart TV display. Transforms data to fit the larger screen and simpler navigation options of smart TVs. Aggregates data and adapts it for the smart TV frontend's requirements.

By having separate BFFs for each frontend, the e-commerce application can provide optimized user experiences across platforms while simplifying frontend development and reducing backend service complexity.

The BFF pattern provides tailored APIs, moves suitable integration work out of the frontend, and lets each frontend-facing backend evolve independently.

## Applying cloud-native patterns to generative AI and agentic AI workloads

Generative AI and agentic AI applications should be designed as cloud-native systems to scale, integrate with enterprise platforms, and run reliably in production. A model call by itself is not an architecture. It is only one component in a larger system. You still need an experience layer, an API layer, a model gateway, a retrieval layer, a memory or state store, a tool gateway, workflow orchestration, policy checks, evaluation, monitoring, and audit logging.

This becomes important when you move beyond a proof of concept. In a proof of concept, a team may connect a user interface directly to a model and show that the model can answer questions or summarize documents. That may be useful for learning, but it is not enough for production. In production, you need authentication, authorization, data protection, input validation, rate limits, cost controls, fallback behavior, error handling, and traceability. You also need to know which data was retrieved, which model was called, which tool was used, what answer was produced, and whether a human approved the action.

For example, an enterprise IT support assistant may receive an incident request from a chat interface. The assistant may retrieve approved runbooks, summarize recent monitoring signals, check service health, call a ticketing API, and recommend a remediation plan. You can use serverless functions for event processing, queues for asynchronous work, event streams for telemetry, managed databases for state, and APIs for controlled access to tools. This gives you a scalable architecture without allowing the AI agent to access every enterprise system directly.

In this type of design, each cloud-native pattern plays a clear role. Stateless services make it easier to scale the agent runtime because any request can be handled by any available compute instance or function. Stateful stores help you manage conversation history, task state, and workflow progress with retention and access controls. Event-driven patterns help you record tool calls, approvals, model responses, evaluation results, and outcomes. Queues help you handle long-running work, retries, and back-pressure when downstream systems are slow. APIs help you expose tools in a controlled way instead of giving the agent direct access to databases or internal systems.

Retrieval also needs a cloud-native design. If the assistant uses enterprise knowledge, you need a document ingestion pipeline, an indexing process, a vector store or search service, metadata filters, access control, and a refresh strategy. For example, a healthcare organization may allow an AI assistant to retrieve policy documents, but only if the user has permission to access those documents. A banking assistant may retrieve product policy, but it should not retrieve restricted customer data unless the request is authorized and logged. The retrieval layer should enforce permissions, freshness, and source traceability.

The tool gateway is another important part of the architecture. Agentic AI systems often need to call tools such as ticketing systems, CRM platforms, payment services, knowledge bases, monitoring systems, or workflow engines. You should not allow the model to call these systems directly. Instead, expose approved actions through a tool gateway or API layer. This lets you validate inputs, apply policy checks, enforce least privilege, log every action, and require human approval for high-risk operations. For example, reading an incident ticket may be low risk, but restarting a production service should require approval and rollback planning.

Cloud-native patterns also help you manage reliability and failure. A model may return an incomplete answer. A retrieval service may be unavailable. A tool call may time out. A workflow may need to pause for approval. You can use retries, timeouts, circuit breakers, dead-letter queues, fallback responses, and escalation paths to keep the system predictable. For example, if the monitoring API is unavailable, the assistant should not invent service health information. It should explain that the signal is unavailable, continue with available evidence, or escalate to a human operator.

Observability is critical for GenAI and agentic AI workloads. Traditional monitoring looks at latency, errors, throughput, and resource usage. AI systems also need to monitor prompt versions, model versions, retrieval quality, tool-call success, cost per request, token usage, policy violations, user feedback, and escalation rates. This helps you understand whether the system is improving or drifting. It also helps operations teams investigate incidents when an AI recommendation is unclear or incorrect.

Security and governance must be designed from the beginning. GenAI systems can be exposed to prompt injection, data leakage, unauthorized retrieval, unsafe tool use, and biased or inaccurate responses. Cloud-native controls such as identity and access management, encryption, network segmentation, secrets management, logging, policy-as-code, and automated guardrails help reduce these risks. For agentic AI systems, you should also define action boundaries, approval rules, audit evidence, and stop conditions.

As a solutions architect, you should use cloud-native patterns to move GenAI and agentic AI from proof of concept to production. The goal is not only to generate a useful answer. The goal is to design a secure, reliable, observable, and cost-aware system that real teams can operate and real business controls can govern. When you apply cloud-native thinking to AI workloads, you make the system easier to scale, monitor, secure, and improve over time.

So far in this chapter, you have learned about various cloud-native architecture design patterns. Now, let's learn about some anti-patterns to avoid.

## Cloud-native architecture anti-patterns

In cloud-native architecture, as with any system design, certain practices are considered **anti-patterns**. An anti-pattern is a method that seems beneficial but typically falls short and can even be detrimental to your application. Here are some common anti-patterns to avoid in cloud-native architecture.

- **Single point of failure**: A single point of failure occurs when a single component's failure can bring down the entire system. Design your cloud-native architecture with redundancy and failover mechanisms to handle such failures gracefully. A cloud application that relies on a single database instance without any backup or replication is vulnerable to a system-wide failure if that instance goes down. Implementing a redundant database setup with replication and automatic failover prevents this scenario.
- **Manual scaling**: Manual scaling involves adding or removing resources to accommodate changes in demand. It can be time-consuming, error-prone, and inefficient. Use a serverless service with auto-scaling that automatically adjusts the number of running instances based on demand. If a streaming service experiences a sudden surge in viewers during a popular event, for example, manually scaling up the infrastructure might not be fast enough. Using serverless services or auto-scaling allows the service to quickly scale up resources to meet demand and scale down once demand subsides.
- **Tightly coupled services**: In a microservice architecture, services should be loosely coupled so they can operate independently. Tightly coupled services can lead to a fragile system that is hard to maintain and evolve. For example, if a payment service and a shipping service on an e-commerce platform are tightly coupled, changes to one can unintentionally affect the other. Designing these services with clear boundaries and APIs allows them to evolve independently.
- **Security risks**: Ignoring security best practices can result in data breaches, unauthorized access, exposed APIs, and unsafe automation. Apply least-privilege access, encrypt data at rest and in transit, protect secrets, validate inputs, and monitor suspicious behavior. For AI-enabled applications, also protect prompts, retrieved context, model outputs, and tool access from misuse.
- **Not monitoring or logging**: Monitoring and logging are necessary for diagnosing issues, optimizing performance, and understanding system behavior. Track application health and retain logs that help diagnose problems. If a cloud application experiences performance issues, this evidence can reveal causes such as increased network latency, resource constraints, or application errors.
- **Ignoring network latency**: Network latency can impact application performance in a distributed system. Design your system to handle network latency gracefully. For example, in a microservices-based e-commerce platform, network latency between services can slow user interactions such as browsing products or checking out. Implementing techniques such as caching, data replication, and asynchronous communication can mitigate these effects.
- **Lack of testing**: Proper testing ensures your application functions as expected and helps identify issues before they reach production. A cloud-native application that processes user data should have comprehensive unit, integration, and end-to-end tests to ensure data processing works correctly, prevent data loss or corruption, and verify proper integration between services.
- **Over-optimization**: Over-optimizing your applications prematurely can make the code complex and hard to maintain. Implementing a highly optimized, custom data structure for a cloud application may slightly improve performance but can also make the code harder to understand, maintain, and adapt to future changes.
- **Not considering costs**: Cloud services can be expensive if not managed properly. Monitor and optimize your cloud resource usage to avoid unexpected costs. Running large virtual machine instances 24/7 for an application with fluctuating demand is, for example, costly. Implementing auto-scaling and using serverless services can optimize costs by adjusting to demand.
- **Uncontrolled access to AI and automation**: Cloud-native systems increasingly include AI assistants, automation workflows, and agentic components. If these components can call tools, query data, or trigger workflows without clear controls, they can create security, compliance, cost, and operational risk. You should govern AI access through approved APIs, policy checks, rate limits, audit logs, human approvals for high-risk actions, and continuous evaluation.

Avoiding these anti-patterns helps keep a cloud-native architecture scalable, maintainable, and secure. Continue to review the design, operations, and monitoring practices as the application evolves.

## Summary

As you learned in this chapter, cloud-native architecture helps you design systems that can scale, recover, change, and operate efficiently in the cloud. You learned that cloud-native design is not only about using cloud infrastructure. It is about using managed services, automation, APIs, events, monitoring, and security practices to build systems that support real business needs.

You started with the core characteristics of cloud-native architecture, including microservices, serverless computing, elasticity, resilience, automation, DevOps practices, statelessness, API-first design, and continuous monitoring. You also learned that modern cloud-native systems must be ready for AI-enabled workloads, in which model gateways, retrieval services, memory stores, tool gateways, and event workflows require the same architectural discipline as any other enterprise system.

You learned how serverless architecture can reduce infrastructure management effort and support event-driven workloads. You also learned how to design for cold starts, concurrency, state management, security, monitoring, testing, cost, and compliance. You then compared stateless and stateful designs and saw why externalizing state is important for scalable cloud-native systems.

You explored microservice architecture and patterns such as Saga, fan-out/fan-in, and service mesh. These patterns help you manage distributed transactions, parallel processing, service communication, security, observability, and resilience. You also learned that service mesh decisions must consider operational complexity and the current platform direction, especially as managed services evolve.

You learned how reactive architecture, queue-based architecture, Pipes-and-Filters, and event-driven architecture help you decouple systems and process work asynchronously. You also reviewed pub/sub and event stream models, including how real-time analytics can use streaming services to detect changes and trigger action.

You explored the Backend for Frontend pattern and learned how it helps you tailor APIs for web, mobile, smart TV, and other user experiences. You also learned how cloud-native patterns apply to generative AI and agentic AI workloads, where systems need controlled tool access, workflow state, retrieval, audit logs, evaluation, and observability. With this understanding, you are better prepared to design cloud-native systems that are scalable, resilient, secure, cost-aware, and ready for continuous improvement.

While you learned about cloud-native architecture patterns in this chapter, the next chapter will take you into **Agentic AI** architecture design patterns. You will learn how to design AI applications that can plan tasks, use tools, retrieve knowledge, manage memory, follow governance controls, and operate safely in production. You will also see how the cloud-native patterns you learned in this chapter provide the foundation for building scalable, secure, and observable agentic AI systems.

