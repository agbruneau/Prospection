# Chapter 9: Performance Considerations

Slow application load times can interrupt transactions, reduce adoption, and result in lost revenue. Therefore, an application's performance is one of the most critical attributes of solution design, as it can affect the growth of your product's adoption.

In the previous chapter, you learned how agentic AI design patterns support complex business problems. In this chapter, you will explore practices for optimizing performance across the layers and components of an architecture. You will also learn how technology choices affect performance over time. The following topics are covered:

- Design principles for high-performance architecture
- Technology selection for performance optimization
- Performance considerations for mobile applications
- Performance considerations for generative AI and agentic AI applications
- Performance testing
- Managing performance monitoring

By the end of the chapter, you will understand application-level metrics, such as latency, throughput, and concurrency. You will also learn to relate them to metrics at each architecture layer, including CPU and memory utilization for compute, IOPS for storage, query latency for databases, and bandwidth and latency for networking. This will help you choose technologies and identify where performance improvements are needed.

## Design principles for high-performance architecture

Performance efficiency focuses on using infrastructure and resources to meet changing demand. As a solutions architect, you should design systems that meet current requirements and can scale or evolve without unnecessary performance loss. Let's examine the main design principles for optimizing workload performance.

### Defining performance goals and latency

Before you tune servers, databases, networks, or models, you should define what good performance means for the workload. A customer-facing checkout page, an internal reporting job, and an AI-powered support assistant do not need the same latency target. For a user-facing application, you may define a target, such as a page response time under 2 seconds during normal traffic and a clear degradation target during peak events. For a batch analytics pipeline, throughput and completion time may matter more than interactive latency. A retailer might aim to complete 99.9% of valid checkout requests without a platform error and confirm orders within three seconds during a promotion, when delays can mean lost sales. A bank might need its overnight risk report available before trading begins, even if individual queries are fast. Turn these needs into measurable **service-level objectives** (**SLOs**) and, where they are contractual commitments, **service-level agreements** (**SLAs**). Those targets guide which parts of the architecture need improvement.

As a solutions architect, you should break the user journey into a latency budget. The budget may include **Domain Name System** (**DNS**) lookup, **Transport Layer Security** (**TLS**) negotiation, network transit, load balancer processing, application execution, database queries, cache lookups, external **application programming interface** (**API**) calls, and response rendering. In a generative AI feature, latency may include retrieval time, prompt construction, model inference, response streaming, and post-processing. This approach helps you identify where optimization will create real user value instead of improving a component that is not on the critical path.

### Reducing latency

Latency can significantly affect product adoption because users expect applications to respond quickly. It does not matter where your users are located; you need to provide an efficient and reliable service for your product to grow. Latency is a measure of the time taken for a packet of data to get from one designated point to another. In simpler terms, it is the delay or lag you experience between initiating an action and seeing the response on your device or system. This delay can be influenced by various factors, including the physical distance between the client and server, the speed of the transmission medium (such as fiber-optic cables or wireless signals), and network traffic. Users expect low latency from real-time applications such as search, checkout, or chat. Delays can reduce engagement, and the user's location can affect response time.

For example, consider that you are browsing a website. When you click a link or press a button, a request is sent from your device to the website's server. This server could be located in the same city as you, or it might be halfway around the world. Latency is the time it takes for your request to travel to the server, for the server to process it, and for it to send back a response. You may not achieve zero latency, but the goal should be to keep the response time within users' tolerance.

As shown in the following diagram, imagine a scenario where it takes 600 milliseconds (ms) for a message to travel from your device to the server. This delay could result from the physical distance the data travels or from routing through intermediary devices, such as routers and switches. If server processing and the return path take another 900 ms, the total latency experienced is 1.5 seconds (1,500 ms). The example is simplified; in a real system, measure outbound network time, processing and queue time, and return network time separately.

![Figure 9.1 – Request-response latency in a client-server model](assets/fig_09_01.png)

*Figure 9.1 – Request-response latency in a client-server model*

Now, any application needs to access the internet to reach a diverse set of global users as consumers. These users expect consistent performance, regardless of their geographic location. It is sometimes challenging because moving data over the network from one part of the world to another takes time.

Various factors, such as the network transmission medium, routing hops, congestion, and propagation distance, can cause network latency. Enterprises commonly use dedicated fiber-optic connectivity between their corporate network and the cloud to make this path more predictable. Organizations can also use a **content delivery network** (**CDN**) to store suitable image and video content near users' locations. Edge locations can also run selected workloads close to the user base.

In addition to network-related problems, latency can occur in various architectural components. Your compute server can experience latency at the infrastructure level because of CPU contention, memory pressure, virtualization overhead, or slow input/output. Disks can also have latency due to slow read and write operations. Storage latency is the time a read or write takes to complete. HDDs incur mechanical delays, while **solid-state drives** (**SSDs**) generally provide lower latency for random access. When selecting storage, compare measured latency, IOPS, throughput, durability, and cost against the application's access pattern.

At the database layer, latency can result from slow reads and writes, hardware bottlenecks, inefficient queries, locks, or network distance. Indexing, partitioning, read replicas, caching, and query changes can help, but each option should be tested against the workload.

Latency and throughput influence one another, but they are not the same measure and are not always directly proportional. Lower latency can allow work to complete sooner, while throughput also depends on capacity, concurrency, request size, and downstream limits. Let's learn more about throughput.

### Improving throughput

Network throughput refers to the amount of data that is successfully transferred over a network in a given period of time. This measure is crucial for understanding how well a network performs under specific conditions and loads. Throughput can be influenced by various factors, including the network's capacity (bandwidth), the quality of the connection, and the protocols used for data transfer. Bandwidth determines the maximum amount of data that can be transferred over the network.

Latency and throughput can influence each other, but one does not determine the other. Low latency means that an individual request or packet completes quickly; high throughput means that more work or data is completed in a given period. To understand the distinction, let's use the analogy of a country's transportation infrastructure.

Let's say that highways with lanes are network pipelines and cars are data packets. Suppose a highway has 16 lanes between two cities. Not all vehicles can reach their destination at the desired time; they may be delayed due to traffic congestion, lane closures, or accidents. Here, latency determines how quickly a car can travel from one city to another, while throughput indicates how many cars can reach their destinations. Using full bandwidth is challenging for a network because of errors and traffic congestion.

Network throughput is measured by the amount of data sent over the network in bits per second (bps). Network bandwidth is the maximum size of the network's pipeline that can be processed. The following diagram illustrates the amount of data transferred between the client and the server:

![Figure 9.2 – Throughput in a network](assets/fig_09_02.png)

*Figure 9.2 – Throughput in a network*

In addition to the network, throughput applies at the storage layer. Storage throughput describes how quickly data can be read from or written to a device. It is often measured in **megabytes per second** (**MB/s**) and is influenced by **input/output operations per second** (**IOPS**), the size of each I/O operation, the access pattern, queue depth, and device or interface limits.

The simplified formula for calculating storage throughput is as follows:

Throughput (MiB/s) = (Average I/O size in bytes × IOPS) / (1024 × 1024)

Here is a breakdown of the formula:

- **Average I/O size** is the average size of each read or write operation, measured in bytes. This varies by workload; for example, database operations may have smaller I/O sizes than large-file streaming workloads.
- **IOPS** measures how many read or write operations the storage can complete in one second. The achievable value depends on the device, access pattern, queue depth, and workload.
- **Throughput in MiB/s** estimates the data-transfer rate of the storage device. It combines the IOPS and the average I/O size to reflect how much data can be moved in and out of the storage system per second.

To express the result in MB/s, the formula divides the product of the average I/O size and IOPS by 1,024², or 1,048,576. Strictly, that binary conversion produces MiB/s, although many storage services display the unit as MB/s. Confirm the service's unit definition when comparing results.

Given 20,000 IOPS and an average I/O size of 4 KB (4 × 1,024 bytes = 4,096 bytes), you can estimate the theoretical throughput as follows:

1. First, convert the I/O size to bytes. 4 KB = 4 × 1,024 = 4,096 bytes
2. Then, apply the throughput formula. Throughput (MiB/s) = (Average I/O size in bytes × IOPS) / 1,048,576
3. Now, substitute the values:
  - Throughput (MiB/s) = (4,096 × 20,000) / 1,048,576
  - Throughput (MiB/s) = 81,920,000 / 1,048,576
  - Throughput (MiB/s) = 78.125 MiB/s

With 20,000 IOPS and an average I/O size of 4 KB, the theoretical upper bound is approximately 78.125 MiB/s. The observed value can be lower if the device, interface, queue depth, or access pattern becomes the limiting factor.

At the operating-system level, storage, network, memory, and scheduler metrics help identify the resource that constrains throughput. At the database level, throughput is determined by the number of transactions a database can process per second. At the application level, throughput can be measured as completed requests or jobs per second, and memory management, garbage collection, and cache use can affect the result.

When you look at latency, throughput, and bandwidth, there is another factor called concurrency, which applies across various architectural components and helps improve application performance. Let's learn more about concurrency.

### Handling concurrency

Concurrency allows an application to make progress on multiple tasks during the same period, rather than waiting for one task to finish before starting another. The tasks may be interleaved on one processor or run at the same time on several processors. This is important in web applications serving many users and in data-processing workloads that handle large volumes of data. Used appropriately, concurrency can improve resource utilization, response time, throughput, and scalability.

Parallelism is another crucial concept in software design, complementing concurrency by enabling the execution of multiple operations simultaneously across different processors or cores. While concurrency involves dealing with many tasks at once (for example, multitasking on a single-core CPU, where tasks are switched rapidly to give the appearance of simultaneous execution), parallelism takes this a step further by truly performing multiple operations at the same time via multi-core processors or distributed systems. This approach significantly speeds up processing times for compute-intensive tasks by dividing the work into small chunks that can be processed in parallel. Applications that process large datasets, perform complex calculations, or can be divided into independent units benefit greatly from parallelism, achieving higher throughput and efficiency.

As illustrated in the following diagram, concurrency is like a traffic light signal that controls where traffic flows between all four lanes. As there is a single thread along which you should pass all traffic, processing in other lanes must stop while traffic in one lane is clearing. In the case of parallelism, there is a parallel lane available, and all cars can run in parallel without interrupting each other, as shown in the following diagram:

![Figure 9.3 – Concurrency versus parallelism](assets/fig_09_03.png)

*Figure 9.3 – Concurrency versus parallelism*

A database is always the central point of architectural design. Concurrency plays an essential role in data handling, as a database must be able to respond to multiple requests simultaneously. Database concurrency is more complicated because one user might be reading a record while another is updating it simultaneously. The database should allow data to be viewed only after it has been fully saved. Ensure the data is completely committed before another user tries to update it.

Concurrency improves performance only when downstream systems can absorb the load. If every request immediately calls the database, payment gateway, search service, or model endpoint, the system can become slower as traffic increases. Backpressure helps the architecture slow intake, queue work, reject low-priority requests, or shed load before a dependency fails.

For example, an e-commerce platform may accept thousands of order events during a flash sale. Instead of processing every downstream task synchronously, the platform can queue or stream inventory updates, confirmation emails, recommendation refreshes, and analytics events. This protects the checkout path while allowing background work to scale independently. The same principle applies to agentic AI workflows, where tool calls and retrieval jobs should be controlled with queue depth, concurrency limits, timeouts, and retry policies.

Caching can significantly improve performance; let's learn about different cache types in architecture.

### Applying caching

In *Chapter 6*, *Solution Architecture Design Patterns*, you learned how to apply caching at various levels of architecture in the Cache-based architecture section. Caching helps improve application performance significantly. Although you have learned about different design patterns for applying cache mechanisms by adding an external caching engine and technologies such as a CDN, it is essential to understand that almost every application component and infrastructure has a cache mechanism. Using the caching mechanism at each layer can reduce latency and improve application performance.

The CPU has its hardware cache at the server level, which reduces latency when accessing data in main memory. The CPU cache includes the instruction and data cache; the data cache stores copies of frequently used data. The cache is also used at the disk level, but it is managed by operating system software (known as the page cache); however, the CPU cache is entirely managed by hardware. The disk cache originates from secondary storage, such as the HDD or SSD. Frequently used data is stored in an unused portion of main memory (that is, the RAM used as the page cache), resulting in quicker access to content.

In modern cloud applications, you should think about caching at several layers: CDN caching for static and semi-static content, edge caching for global users, application caching for repeated business lookups, database caching for hot queries, and semantic or prompt caching for generative AI workloads. For example, a product detail page may cache images at the CDN, product attributes in an application cache, inventory reads with short time-to-live rules, and repeated AI-generated product summaries using prompt or response caching where business rules allow it.

Database engines and services may cache data pages, query plans, metadata, or query results to reduce repeated work. The cache location, eviction policy, consistency behavior, and invalidation rules vary by product and configuration. Review those details before relying on a database cache for performance or freshness.

You have a DNS cache at the network level that stores the web domain name and corresponding IP address locally on the server. If you revisit the same website domain name, DNS caching allows a quick DNS lookup. The operating system manages the DNS cache and contains all recent website visits. You learned about client-side cache mechanisms, such as the browser cache, and caching engines, such as Memcached and Redis, in *Chapter 6*, *Solution Architecture Design Patterns*.

In this section on design principles for high-performance architecture, you learned about the original design factors, such as latency, throughput, concurrency, and caching, that need to be addressed to optimize architectural performance. Each component of the architecture (whether it is a network at the server level or an application at the database level) has a certain degree of latency and concurrency issues that need to be addressed.

You should design your application for the desired performance because improving performance comes at a cost. The specifics of performance optimization may differ from application to application. The solution architecture needs to direct the effort accordingly; for example, a stock-trading application cannot tolerate even sub-millisecond latency. On the other hand, an e-commerce website can live with a couple of seconds' latency. To overcome performance challenges, let's learn how to select technology at various architectural levels.

## Technology selection for performance optimization

In Chapters 5, 6, 7, and 8, you learned about various design patterns, including microservice, event-driven, cache-based, stateless, and agentic AI patterns. An organization may choose a combination of these design patterns depending on its solution's design needs. You can have multiple approaches to architecture design, depending on your workload. Once you have finalized your strategy and begun implementing your solution, the next step is to optimize your application. To optimize your application, you must collect data through load testing and define benchmarks based on your application's performance requirements.

Performance optimization is a continuous improvement process in which you need to be cognizant of optimal resource utilization from the beginning of solution design until after the application's launch. Changes in traffic patterns, user behavior, and business goals can change the required throughput, latency, and service-level targets. Monitor performance and resource use against those targets, then adjust capacity or architecture as needed. You need to choose the right resources based on the workload or tune the application and infrastructure configuration. For example, you might select a NoSQL database to store your application's session state and store transactions in a relational database.

For analytics and reporting purposes, you can offload your production database by loading data from the application database into data warehousing solutions and creating reports from there.

In the case of servers, you can choose a virtual machine or containers. You can take an entirely serverless approach to building and deploying your application code. Regardless of your approach and application workload, you need to choose the primary resource type: compute, storage, database, or network. Let's look in more detail at how to select these resource types for performance optimization.

### Making a compute choice

In this section, you will see the term compute used instead of server because software deployments are not limited to servers. A public cloud provider such as AWS has serverless offerings in which the provider manages the underlying servers. One **function-as-a-service** (**FaaS**) offering is AWS Lambda. Other public cloud providers offer similar services; for example, Microsoft Azure has Azure Functions, and GCP has Cloud Run Functions.

However, organizations still make the default choice of using servers with virtual machines. Containers are also becoming popular as the need for automation and resource utilization has increased. Containers are becoming the preferred choice, especially for microservice application deployment. The optimal choice of computing, whether you want to choose server instances, containers, or go serverless, depends upon your application's use case. Let's look at the various computing choices.

The following table provides a snapshot of the differences among the processor types. It compares their primary uses, ease of programming, core structures, cost implications, and suitability for parallel processing. The types include CPUs, **graphics processing units** (**GPUs**), **field-programmable gate arrays** (**FPGAs**), and **application-specific integrated circuits** (**ASICs**). Let's first define each term:

- **CPU**: The primary processor within a computer that performs most of the data processing operations, often referred to as the "brain" of the computer.
- **GPU**: A specialized electronic circuit designed to rapidly manipulate and alter memory to accelerate the creation of images in a frame buffer intended for output to a display.
- **FPGA**: An integrated circuit designed to be configured by a customer or a designer after manufacturing; hence "field-programmable.".
- **ASIC**: A chip customized for a particular use, rather than intended for general-purpose use. You might use one or more of these processing unit choices as your workload varies.

| **Feature** | **CPU** | **GPU** | **FPGA** | **ASIC** |
| --- | --- | --- | --- | --- |
| **Primary use** | General-purpose applications | Graphics processing, large data use cases | Programmable hardware for specific tasks | Custom integrated circuits for specific applications |
| **Programming ease** | Easy | Requires knowledge of specific libraries (e.g., CUDA) | Complex, requires hardware programming | N/A (hardware is custom-designed) |
| **Multitasking** | Yes | Limited by design focus on parallelism | Yes, with reconfiguration | No, single-purpose |
| **Versatility** | High | Moderate | Moderate, reconfigurable for tasks | Low, application-specific |
| **Performance measure** | GHz (billions of cycles per second) | TFLOP (trillions of floating-point operations per second) | Not typically measured in Flops (floating point operations per second) | Optimized for power consumption and performance |
| **Core structure** | Few large cores | Thousands of small cores | Logic elements that can be reconfigured | N/A (custom-designed) |
| **Parallel processing** | Limited | High, with Massively Parallel Processing (MPP) | Accommodates MPP, configurable as CPU | Optimized for specific applications |
| **Cost** | Low | Higher than CPUs | Higher than CPUs and GPUs, requires customization | Highest, due to custom design and long development cycle |
| **Power consumption** | Moderate | High | Low | Optimized for the application |
| **Flexibility** | Versatile for a range of applications | Specific to compute-intensive applications | Reconfigurable but requires development | Fixed, requires redesign for changes |
| **Development cycle** | Short | Short to moderate | Long, due to the need for customization | Longest, hardware-level redesign needed |

*Table 9.1 – Comparison of the various processor types*

The preceding table compares broad processor trade-offs. ASICs can provide high efficiency for their intended operation but have a long development cycle and limited flexibility. CPUs are highly flexible and support a wide range of workloads.

CPUs are widely used for general-purpose computing. GPUs are common in compute-intensive parallel workloads, while FPGAs can support customized processing when the development effort is justified. Public cloud providers, including AWS, offer instances or services based on several of these processor types.

Compute selection also includes Arm-based cloud processor families and AI accelerators. Graviton-based instances may improve price performance when the application stack and dependencies support the architecture. For machine learning training or high-throughput inference, GPUs and purpose-built accelerators such as AWS Trainium and AWS Inferentia may be more suitable. You should benchmark your own workload because performance depends on the code path, runtime, libraries, network behavior, and data-access pattern.

You may also hear about **accelerated processing units** (**APUs**), which combine CPU and GPU capabilities in one package. Some system-on-chip designs also include **digital signal processor**s (**DSPs**) or other specialized accelerators for real-time signal processing.

Let's learn more about other popular compute-type containers that are rapidly gaining popularity because of their ability to optimize resource use within the virtual machine.

#### Working with containers

In *Chapter 6*, *Solution Architecture Design Patterns*, you learned about the benefits of container deployment in the section titled *Deploying an application with a container*. The use of containers is becoming the norm for deploying complex microservice applications today due to their ease of automation and resource-utilization efficiency. Various platforms are available for container deployment.

Because of their popularity and portable packaging model, containers have become the first choice for building cloud-agnostic platforms. You can deploy containers in your on-premises data center and manage them through your cloud. Also, you can use a relocation approach to move a container from on-premises to the cloud, although environment-specific networking, identity, storage, or platform configuration may still be required.

You can build a multi-cloud platform with containers, and now each major public cloud vendor provides tools for managing a container environment across multiple platforms. For example, AWS provides **Elastic Container Service** (**ECS**) Anywhere, enabling you to easily run and manage container workloads on customer-managed infrastructure. Similarly, GCP offers **Google Kubernetes Engine (GKE),** which provides container management across on-premises and other cloud platforms. Let's learn about some of the most popular choices in the container area, their differences, and how they work together.

##### Docker

Docker is a widely used container technology. It allows you to package an application and its dependencies into a container and run it in compatible operating-system environments. Docker provides portable packaging capabilities for software applications, making the overall software development, testing, and deployment process simpler and more accessible.

For performance, the main container design concern is not only portability. You should also optimize image size, startup time, CPU and memory limits, node placement, autoscaling signals, and interservice network calls. A smaller image can reduce deployment time and cold-start impact. Correct resource requests and limits help Kubernetes schedule workloads more predictably and avoid noisy-neighbor behavior.

Docker containers help you build a more complex multilayer application. For example, you need to run the application server, a message broker, and supporting services together. In that case, you can run them side by side using different Docker images and establish communication between them. Each of these layers may have modified library versions, and Docker allows them to run on the same computing machine without conflicts. Databases and other stateful services still require deliberate storage, backup, availability, and lifecycle design.

Docker container images are portable from one system to another, either over a local network or across the internet via Docker Hub. You can manage and distribute your container using a Docker Hub container repository. Suppose you make changes in the Docker image that cause environmental issues. In that case, it is easy to revert to the working version of the container image, provided the application and data changes remain backward compatible.

When using Docker, the development team builds an application and packages it with the required dependencies into a container image. This application image is run in a container on the Docker host. Just as you manage code in a repository such as GitHub, a Docker image should be stored in a registry. Docker Hub is a public registry, and other public cloud vendors provide their own registries, such as **Amazon Elastic Container Registry** (**Amazon ECR**) and **Azure Container Registry**. In addition, you can have a private registry on-premises for your Docker images.

Public cloud providers such as AWS provide container management platforms, such as **Amazon Elastic Container Service** (**Amazon ECS**). Amazon ECS orchestrates containers on Amazon EC2 or AWS Fargate. AWS also provides a serverless option for container deployment with Amazon Fargate, which lets you run containers without provisioning virtual machines.

Complex enterprise applications are built based on microservices that may span multiple containers. Managing multiple Docker containers as part of a single application can be complicated. Kubernetes helps solve the challenges of multi-container environments; let's learn more about it.

##### Kubernetes

Kubernetes excels at managing and orchestrating multiple containers in production settings, functioning as a comprehensive container orchestration system. It supports hosting Docker containers on either physical servers or virtual machine nodes, which are commonly referred to as worker nodes. Kubernetes efficiently coordinates operations across a cluster of nodes, automating tasks such as deployment, scaling, and management of containerized applications, ensuring smooth and reliable application performance across the infrastructure.

Kubernetes makes your application self-healing by replacing unresponsive containers when an application error occurs. It also provides horizontal scaling and blue-green deployment to prevent downtime. Kubernetes distributes incoming user traffic across containers and manages shared storage among them.

The following diagram illustrates how Kubernetes and Docker work together to orchestrate your software application. Kubernetes handles network communication between worker nodes and Docker containers:

![Figure 9.4 – Docker and Kubernetes](assets/fig_09_04.png)

*Figure 9.4 – Docker and Kubernetes*

Docker operates as an individual component of the application, and Kubernetes handles orchestration to ensure all these components work together as designed. It is easy to automate overall application deployment and scaling with Kubernetes. In Docker, containers are hosted on nodes, and each container on a single node shares the same IP space. In Docker, you must manage connections between containers by resolving IP conflicts. Kubernetes solves this problem by maintaining a primary instance that tracks all nodes hosting Pods.

Kubernetes's primary node assigns an IP address and hosts a key-value store for container configuration, as well as a kubelet to manage containers. The kubelet is the primary "node agent" that runs on each node and ensures that the containers defined in the Pods are started and continue running. Docker containers are grouped into Pods that share the same IP address. This entire setup is called a Kubernetes cluster.

Kubernetes is complex to maintain. Cloud providers supply their own management tools for it. For example, AWS provides Amazon Elastic Kubernetes Service (EKS) to simplify Kubernetes cluster management. OpenShift is another Kubernetes distribution, managed by Red Hat, offered as **Platform as a Service** (**PaaS**). Similarly, Microsoft Azure provides **Azure Kubernetes Service** (**AKS**), and GCP provides **Google Kubernetes Engine** (**GKE**), offering a simple way to deploy, scale, and manage Kubernetes automatically.

Containers isolate applications and package their dependencies while sharing the host operating system kernel. They can improve deployment consistency and resource use without a separate guest OS for each application. For ultra-low-latency workloads, benchmark the full deployment; dedicated or bare-metal hosts may help when resource contention or infrastructure overhead affects the latency target.

#### Going serverless

In recent years, serverless computing has become possible due to the popularity of public cloud solutions from providers such as Amazon, Google, and Microsoft. Serverless computing allows developers to focus on their code and application development without worrying about the underlying provisioning, configuration, and scaling of infrastructure. Serverless solutions abstract server management and infrastructure decisions from developers, allowing them to focus on their area of expertise and the business problem they are trying to solve. FaaS is one serverless execution model, as introduced earlier.

FaaS offerings are available from AWS Lambda, Microsoft Azure Functions, and Google Cloud Functions. For example, you can write your code in the cloud editor, and AWS Lambda handles the computing infrastructure underneath to run and scale your function. You can design an event-based architecture or RESTful microservices by adding an API endpoint using Amazon API Gateway and AWS Lambda functions. Amazon API Gateway is a managed cloud service that provides RESTful and WebSocket APIs as front ends for Lambda functions and enables real-time communication between applications. You can further break down your microservice into small tasks that can be scaled automatically and independently.

With FaaS, charges are commonly based on requests, execution, and configured resources, although provisioned capacity and connected services can still incur cost while no request is running. Functions can scale independently and the platform provides managed availability features. However, orchestrating thousands of functions can be difficult, and predicting scaling costs can be challenging. FaaS can suit scheduled jobs, web requests, and message processing when its limits and startup behavior fit the workload.

Serverless performance design should include cold-start behavior, function memory sizing, initialization logic, downstream connection reuse, and concurrency limits. For latency-sensitive APIs, you may use options such as provisioned concurrency or runtime-specific startup optimization. For example, AWS Lambda SnapStart can reduce startup latency for supported Java, Python, and .NET runtimes by restoring initialized execution environments from a snapshot. This is useful for interactive APIs and bursty workloads where startup delay affects the user experience.

In this section, you learned about the various computing choices you can make for performance optimization. You looked at server instances, containers, and serverless options.

You need to select the right computing services for your application's requirements. No rule forces you to choose a particular type of computing; it is all about your organization's choice of technology, the pace of innovation, and the nature of the software application.

There is no universal mapping from architecture style to compute model. A monolith may run on a virtual machine, bare-metal host, container, or serverless platform; microservices can use containers or serverless services; and event-driven applications can use several compute models. Select the option that meets the measured performance, operability, portability, and cost requirements.

Let's learn about another important aspect of your infrastructure and how it can help you optimize performance.

### Making a storage choice

Storage plays a pivotal role in the performance of any software application, and the concept of **data affinity** is crucial when discussing storage. Data affinity refers to the strategic placement of data in proximity to the application that consumes it, to reduce latency, improve performance, and ensure efficient data retrieval.

In a multi-cloud or hybrid cloud environment, the notion that all storage must be in immediate proximity to the application server does not always hold. Modern distributed systems are designed to allow data to reside in multiple locations, whether on-premises or on different cloud providers, while still maintaining acceptable levels of latency and performance. This flexibility is crucial for organizations that use various cloud services or for those with data residency requirements mandating that certain data remain within specific geographical or jurisdictional boundaries.

However, deciding where to store data, whether close to the application service or in a different location, requires careful consideration of several factors:

- **Latency requirements**: The acceptable delay between a request and a response can significantly influence where data should be stored. Applications requiring real-time access to data might necessitate storage solutions with minimal latency, often implying close physical or network proximity.
- **Data sovereignty and compliance**: Legal and regulatory requirements may dictate where data can be stored and processed, so the architecture must align with these mandates.
- **Cost considerations**: Storing and accessing data across different locations or clouds can incur additional costs. It is essential to balance performance needs with budget constraints, especially when considering data egress fees in cloud environments.
- **Bandwidth and throughput**: The available network bandwidth and throughput between the application server and the data storage location can affect performance. High bandwidth and throughput can mitigate some latency issues, allowing for more flexible data storage options.
- **Data access patterns**: Understanding how your application accesses data (for example, frequently versus rarely accessed) can help you choose the right storage location. Frequently accessed data might benefit from being closer to the application to speed up access times.
- **Disaster recovery and availability**: Data resilience strategies may require data to be replicated across multiple geographic locations to ensure availability in the event of failures.

In multi-cloud strategies, implementing caching, data replication, or edge computing solutions can help maintain performance standards by keeping a synchronized copy of critical data close to the application, regardless of the primary data storage location. These approaches allow applications to access data with minimal latency, even if the primary data source is geographically distant.

Selecting the appropriate storage depends on a thorough analysis of these factors. You should aim to strike a balance between operational requirements, performance, cost, and compliance. The ultimate goal is to architect a solution that meets the application's performance needs while adhering to organizational, legal, and budgetary constraints.

You first need to decide whether your data will be stored in block, file, or object storage. These are storage formats that represent data differently. Let's look at this in more detail.

#### Working with block storage and storage area networks (SANs)

Block storage divides data into blocks and stores them as chunks. Each block has a unique ID, allowing the system to place data wherever it is most easily accessible, since blocks do not store any metadata about files. Hence, a server-based operating system manages and uses these blocks on the hard drive. Whenever the system requests data, the storage system retrieves the blocks and returns the result to the user.

Block storage deployed in a **storage area network** (**SAN**) provides networked block storage. It is commonly used when a large amount of data needs to be stored and accessed frequently, for example, in database deployments, email servers, application deployments, and virtual machines.

SAN storage is sophisticated and supports complex, mission-critical applications. It is a high-performance storage system that transfers block-level data between the server and storage; however, SANs are expensive and should be used for large-scale enterprise applications that require low latency.

To configure your block-based storage, you must choose between an SSD and an HDD. HDDs provide lower-cost capacity but have mechanical latency and need a lot of power and cooling. SSDs use semiconductor storage and usually provide lower latency and higher IOPS, although price, endurance, and performance vary by device or service tier, as do power and cooling requirements.

#### Working with file storage and network-attached storage (NAS)

File storage has been around for a long time and is widely used. In file storage, data is stored as a single piece of information and is organized inside folders. When you need to access the data, you provide the file path and retrieve the data files; however, a file path can become complicated as files are nested within multiple folder hierarchies.

Each record has limited metadata, including the filename, creation time, and up-to-date timestamps. Consider the analogy of a library, where you store books on shelves and keep a log of each book's location.

NAS is a file storage system connected to a network that gives clients a shared place to store and access files. It can manage permissions, file locking, and other controls that protect concurrent access. NAS works well for file-sharing systems, home directories, content repositories, and some archives. However, deeply nested directories and very large namespaces can be difficult for some file systems to manage. A workload with billions of independently addressed items or a need for rich custom metadata may be better suited to object storage, depending on the service and access pattern.

#### Working with object storage and cloud data storage

Object storage bundles data with a unique identifier and customizable metadata. Object storage uses a flat address space, in contrast to the hierarchical addresses in file storage or the addresses distributed across a set of blocks in block storage. A flat address space makes it easier to locate and retrieve data quickly, regardless of the data storage location. Object storage can support very large namespaces, although scale and performance limits remain service-specific.

Object storage metadata can include many details, such as the object name, size, timestamp, and so on, and users can customize it to add more information than tagging in file storage provides. A simple API call can access data, and storage is very cost-effective. Object storage performs best for high-volume, unstructured data; however, objects are usually written or replaced as complete objects, although multipart and service-specific update operations may be available. This access model is generally not a direct substitute for database block storage.

Cloud object storage, such as **Amazon Simple Storage Service** (**Amazon S3**), provides highly scalable storage with designed availability and durability characteristics that depend on the selected service and storage class. In Amazon S3, each object is addressed by a key that is unique within its bucket, and prefixes can be used to organize or filter keys.

Object storage is also evolving to meet the needs of performance-sensitive workloads. For example, Amazon S3 Express One Zone is designed for frequently accessed data that needs consistent single-digit millisecond access within a single Availability Zone. This kind of storage can be useful when compute and data are collocated, and the application needs lower object access latency. You should still evaluate availability, data placement, replication, lifecycle, and access pattern before choosing it for a production workload.

The following diagram shows all three storage systems in a nutshell:

![Figure 9.5 – Data storage systems](assets/fig_09_05.png)

*Figure 9.5 – Data storage systems*

As shown in the preceding diagram, block storage stores data in addressable blocks. It often suits a database or application that needs low-latency access to a volume and manages its own filesystem or block layout. File storage organizes data in a hierarchical folder structure and can allow multiple clients to access shared files through a file protocol. Object storage places data in buckets and associates each object with an identifier and metadata. It commonly supports static content, such as images and video, as well as backups, logs, and high-volume analytics datasets. Object access usually occurs through an API rather than a mounted block device. Select among these models by access pattern, I/O size, latency, throughput, sharing, consistency, durability, recovery, namespace scale, and cost requirements.

**Direct-attached storage** (**DAS**) is attached directly to a host server. Its scalability, sharing, and availability characteristics depend on the host and storage design.

Magnetic tape remains useful for backup and archival workloads because of its capacity and cost profile, but its access latency makes it unsuitable for an interactive application path.

Often, you will need to increase throughput and data protection for a mission-critical application, such as a transactional database. This may be achieved through a SAN, cloud block storage, database-managed replication, or a combination of controls.

Select the storage solution that matches your access pattern to maximize performance. Various options are available with a cloud offering for your block, file, and object storage methods. For example, the AWS public cloud provides **Amazon Elastic Block Store** (**Amazon EBS**) as cloud block storage and **Amazon Elastic File System** (**Amazon EFS**) as managed network file storage.

Amazon S3 provides object storage. Microsoft Azure provides Azure Disk Storage for block storage, Azure Files for managed file shares, and Azure Blob Storage for object storage.

#### Storage for databases

Choosing the right type of storage for database performance is important for efficient operation. The selection often depends on the specific requirements of the database workload, such as IOPS, database size, the geographical location of data access, and the nature of the database operations (**Online Transaction Processing** (**OLTP**) versus **Online Analytical Processing** (**OLAP**)). The following table outlines the selection criteria and the suitability of various storage types for databases:

| Storage type | IOPS/capability | Suitable database size | Location considerati on | Best use case | Suitability |
| --- | --- | --- | --- | --- | --- |
| SSD | High | Small to large | Near to application server | OLTP and OLAP | Highly suitable for most databases, especially where high IOPS and low latency are critical. |
| HDD | Moderate to low | Large | Near to application server | Large OLAP | Suitable for large, infrequently accessed databases or where cost is a concern, but not recommended for high-performance OLTP systems. |
| NAS | Low to moderate | Small to medium | Flexible, can be off-premises | OLAP and backup | Suitable for databases with moderate performance requirements or for backup/archival purposes. |
| SAN | High | Large | Flexible, preferably nearby | OLTP and OLAP | Very suitable for large databases requiring high IOPS, throughput, and scalability. Can be on-premises or cloud-based. |
| Cloud storage | Variable | Variable | On-premises or cloud | OLTP and OLAP | Suitable for a wide range<br>of database sizes and types. Performance and suitability depend on specific cloud service offerings. |

*Table 9.2 – Comparison of various storage types*

In multicloud or hybrid environments, data sovereignty and compliance, read and write access patterns, network latency, bandwidth, resilience, and cost also affect the decision. These factors are especially important when databases are accessed over a **wide area network** (**WAN**), where distance and congestion can impede performance.

Now that you have learned about the compute and storage choices required to achieve optimal performance, let's look at the next critical component of application development: the database. Choosing the right database for the right need will improve your application's performance and reduce overall application latency. Different types of databases are available, and choosing the correct one is critical.

### Making a database choice

Often, you will want to standardize on a common platform and use a database for ease of management; however, consider using a different database solution based on your data requirements. Selecting the incorrect database solution can impact system latency and performance.

The database you choose will depend on your application's availability, scalability, data structure, throughput, and durability requirements. There are multiple factors to consider when choosing which database to use. For example, the access pattern can significantly impact the selection of a database technology, depending on the number of users and the frequency of data access. It would be best to optimize your database based on the access pattern.

Databases generally have a configuration option for workload optimization. You should consider the configuration for memory, cache, storage optimization, and so on. You should also explore the operational aspects of database technologies regarding scalability, backup, recovery, and maintenance. Let's look at the different database technologies that can be used to fulfill the database requirements of applications.

#### OLTP databases

Most traditional relational databases support OLTP. The transactional database is the oldest and most popular method of storing and handling application data. Some examples of relational OLTP databases are Oracle, Microsoft SQL Server, MySQL, PostgreSQL, MariaDB, and Amazon Aurora. Managed services such as Amazon RDS run supported relational engines. The data access pattern for OLTP commonly involves fetching a small dataset by looking up its ID. A database transaction means that either all related database updates are completed or none are.

The relational model enables the processing of complex business transactions in applications such as banking, trading, and e-commerce. It enables you to aggregate data and create complex queries using multiple joins across tables.

While optimizing your relational database, you need to consider including the following optimizations:

- A database server that includes computing, memory, storage, and networking
- Operating system-level settings, such as the storage volume, volume management, and block size
- Database engine configuration and partition as required
- Database-related options, such as schema, index, and view

Scaling can be tricky for relational databases, because vertical scaling eventually reaches the capacity limit of the selected system or service. Utilize read replicas to distribute the read load. This allows you to offload read queries from the primary database to one or more replicas, thereby enhancing the system's read capacity. Implement partitioning (sharding) to scale writes. By dividing a larger database into smaller, more manageable pieces (partitions or shards), each with a subset of the data, you can distribute the write load across multiple servers or instances, improving write performance. Some engines and services also provide distributed or horizontal scaling, with additional consistency and operational trade-offs.

In *Chapter 6*, Solution Architecture Design Patterns, you learned how to scale a relational database in the Database handling in the application architecture section.

OLTP databases are suitable for large and complex transactional applications; however, a transactional store may not be the best system when a large amount of data must be aggregated and queried. Also, with the internet boom, a lot of unstructured data is coming from everywhere, and some unstructured or semi-structured access patterns may not fit a relational model efficiently. In this case, a nonrelational (NoSQL) database may be appropriate. Let's learn more about how to handle them.

#### Non-relational databases

A lot of unstructured and semi-structured data is produced by applications such as social media programs, the **Internet of Things** (**IoT**), clickstream data, and logs, which have very dynamic schemas. These data types may have different schemas for each record set. Storing this data in a relational database could be very tedious. Everything has to be filed in a fixed schema, which can either cause lots of null values or data loss. Nonrelational databases, commonly referred to as NoSQL ("Not Only SQL" or "Non-SQL"), provide a flexible approach to data storage and management. Unlike traditional relational databases, which require a fixed schema before data can be stored, NoSQL databases allow you to store and manage data with more flexible schema constraints, depending on the database model. Records with a variable number of columns can be stored in the same table. NoSQL products include several database models and do not all provide the same query, consistency, indexing, or transaction capabilities.

NoSQL databases can store large volumes of data and provide low access latency. Many are designed to scale horizontally by adding nodes, although the mechanism and trade-offs vary by product. They are an excellent choice for storing user session data and making your application stateless, enabling horizontal scaling without compromising user experience. You can develop a distributed application on top of a NoSQL database, which provides good latency and scalability. Capabilities vary by product: some support transactions, secondary indexes, aggregations, or limited joins, while others require denormalization or application-side composition.

NoSQL options include Cassandra, HBase, and MongoDB, which can be installed in clusters or consumed as managed services. AWS provides Amazon DynamoDB, a managed NoSQL database designed for single-digit millisecond performance at scale. **Amazon DynamoDB Accelerator** (**DAX**) can provide microsecond response times for eligible cached reads.

OLTP databases support transactional workloads, but they are not always the best choice for scanning and aggregating large datasets. Data warehousing needs are more analytical than transactional, and analytical queries can compete with the application workload. OLAP platforms are designed to fill this gap; let's learn more about them.

#### OLAP databases

OLTP and NoSQL databases can support application workloads, but large-scale analysis often uses an OLAP data warehouse. Analytical queries may scan many records while returning only a few columns or aggregate values. Modern warehouses use columnar storage and **massively parallel processing** (**MPP**) to improve this work. Unlike row-oriented databases, which store the values for one record together, columnar storage organizes values by column. Compression and the ability to read only the required columns can reduce the amount of data processed by a query.

The columnar format means you do not need to scan the entire table when you need to aggregate data from only one column. For example, if you want to determine your inventory sales in a given month, there may be hundreds of columns in the order table, but you only need to aggregate data from the purchase column. With a columnar format, you will scan only the purchase column, reducing the amount of data scanned compared to the row format and improving query performance.

With MPP, you store data in a distributed manner across child nodes and submit queries to the leader nodes. Based on your partition key, the leader node will distribute queries to the child nodes. Each node then picks up part of a query to perform parallel processing. The leader node then collects the subquery result from each child node and returns your aggregated result. This parallel processing helps you execute the query faster and process large amounts of data more quickly.

You can use this kind of processing by installing software such as IBM Netezza or Microsoft SQL Server on a virtual machine, or by opting for a more cloud-native solution such as Snowflake. AWS, as a public cloud provider, offers the petabyte-scale data warehousing service Amazon Redshift, which uses a columnar format and an MPP architecture. You will learn more about data processing and analytics in *Chapter 15*, *Data Engineering for Solution Architecture*.

You need to store and search a large amount of data, especially when you want to find a specific error in your logs or build a document search engine. For this kind of capability, your application needs to create data search functionality. Let's learn about data search functionality.

#### Building a data search functionality

Often, you need to search a large volume of data to solve issues quickly or get business insights. Searching your application's data will help you access and analyze detailed information from different perspectives. To search for data with low latency and high throughput, you need search engines.

Elasticsearch is a search and analytics engine; it is built on top of the Apache Lucene library. Apache Lucene is a free and open-source software library that is the foundation of many popular search engines. The **Elasticsearch, Logstash, and Kibana** (**ELK**) Stack is easy to use for discovering large-scale data and automatically indexing it for search. Because of its properties, multiple tools have been developed around Elasticsearch for visualization and analysis. For example, Logstash works with Elasticsearch to collect, transform, and analyze a large amount of an application's log data. Kibana has an in-built connector with Elasticsearch that provides a simple solution for creating dashboards and analyzing indexed data. Elasticsearch can be deployed on virtual machines and scaled horizontally by adding new nodes to the cluster to increase capacity. AWS provides Amazon OpenSearch Service, a managed search and analytics service based on OpenSearch. Validate compatibility and migration requirements before treating Elasticsearch and OpenSearch as interchangeable.

For generative AI and knowledge assistant applications, search performance now often includes vector search and hybrid retrieval. You should evaluate the choice of embedding model, chunk size, metadata filters, index freshness, recall, reranking latency, and permission filtering. A retrieval layer that returns the right context quickly may create a much better user experience than one that returns more documents but adds several seconds to every request.

In this section, you learned about the various database technologies and where they are used. Your applications can use a combination of database technologies for their different components to achieve optimal performance. For complex transactions, you may use a relational OLTP database, and to store and process unstructured or semi-structured data, a nonrelational NoSQL database may be appropriate. A NoSQL database may suit an access pattern that requires low latency over multiple geographical regions and when you need to handle complex queries at the application layer, such as in a gaming application. If you need to perform large-scale analytics on structured data, consider an OLAP database in a data warehouse.

Let's look at another critical architecture component: networking. Networking connects servers, services, and users, and its design directly affects application performance.

### Improving network performance

In this era of fast internet availability in almost every corner of the world, applications are expected to have a global user reach. Any delay in the system's response time depends on the request load and the end user's distance from the server. If the system is unable to respond to user requests promptly, it can have a ripple effect by consuming all the system's resources and accumulating a considerable backlog of requests, which will degrade overall system performance.

To reduce latency, you should simulate the user's location and environment to identify any gaps. Using your findings, you should design regional server placement and a caching mechanism to reduce network latency; however, the choice of network solution for an application depends on the application's networking speed, throughput, and latency requirements. An application to handle a global user base needs fast connectivity with its customers, and location plays an important role. A CDN can place cacheable content near users, but it will not shorten a dynamic request whose main delay comes from a distant database, third-party API, or model endpoint.

For global applications, you should also consider whether the architecture needs regional active-active deployment, global traffic acceleration, edge termination, or private connectivity to critical dependencies. The best option depends on where users are located, where data is allowed to reside, and which part of the request path contributes most to latency. Optimizing DNS alone will not help if most delay comes from a distant database, a slow third-party API, or a model endpoint in another region.

In *Chapter 6*, *Solution Architecture Design Patterns*, you learned how to use a CDN to put data near your user's location in the section titled Cache-based architecture. There are various CDN solutions available with an extensive network of edge locations. You can use a CDN if your application is static-content-heavy, for example, if you need to deliver a large amount of image and video content to your end user. Some of the more popular CDN solutions include Akamai, Cloudflare, and Amazon CloudFront (provided by AWS).

#### Using edge computing

Edge computing is a distributed computing paradigm that brings computation and data storage closer to where they are needed, improving response times and reducing bandwidth usage. Edge resources may range from devices and gateways to provider edge services or small regional facilities. Edge computing has emerged as an option for optimizing software application performance, mainly when latency, bandwidth, and real-time data processing are critical. You can use edge computing to improve application performance, especially for applications with a globally distributed user base.

Consider a scenario in which a renowned global social media platform, such as Facebook, X, or TikTok, experiences a surge in user activity due to a live event, such as a major sporting event or a celebrity announcement. In the traditional model, centralized servers may need help to handle the massive influx of requests, resulting in slower load times and potential disruptions. A content delivery network can cache eligible images, video segments, and static files near users, while edge compute can perform selected request processing when the platform and data requirements allow it.

For example, when a user in Tokyo accesses a global social media site during a high-traffic event, a nearby point of presence may serve cached images, video segments, or static files instead of retrieving every object from a distant origin. This can reduce origin load and shorten delivery for cache hits. Dynamic operations, personalized feeds, writes, and cache misses may still travel to regional or central services, so measure the complete request path before attributing the improvement to the edge location alone.

Moreover, Akamai's edge servers may also integrate security controls, such as **Distributed Denial of Service** (**DDoS**) protection and **Web Application Firewall** (**WAF**) capabilities, although these controls require separate configuration and do not secure the application automatically. Amazon CloudFront, tightly integrated with AWS, also provides CDN and edge capabilities.

Beyond social media, edge computing is transforming various industries. In autonomous vehicles, for example, edge devices process sensor data in real time to make split-second decisions, ensuring road safety. In IoT systems, edge computing enables smart devices to analyze data locally, reducing latency and conserving bandwidth. For instance, a smart thermostat can adjust its temperature settings based on local sensor data without requiring constant communication with centralized servers.

In healthcare, edge computing is utilized for remote patient monitoring. Wearable devices equipped with edge processing capabilities can analyze health data in real time and send alerts to healthcare providers or patients if anomalies occur, enabling timely interventions.

By bringing computation closer to data sources and end users, edge computing enhances performance, responsiveness, and scalability, making it an important technology for improving application performance.

Let's look at some DNS routing strategies to achieve low latency if your application is deployed globally.

#### Defining a DNS routing strategy

You may deploy your application across multiple geographic regions to achieve global reach. When resolving a user request, DNS maps the domain name to an appropriate endpoint according to the configured routing policy. The network then carries the request to that endpoint. For example, when you enter `amazon.com` in a browser, DNS resolves the name to an address for an Amazon endpoint; DNS does not carry the request itself.

AWS provides a DNS service called Amazon Route 53, where you can define a different kind of routing policy as per your application's needs. Amazon Route 53 provides DNS services to simplify domain management. The following are the most common routing policies:

- **Simple routing policy**: As the name suggests, this is the most straightforward routing policy and does not involve any complications. It is helpful to route traffic to a single resource, such as a web server that delivers information for a specific website.
- **Failover routing policy**: This routing policy requires you to achieve high availability by configuring active-passive failover. If your application goes down in one region, all the traffic can automatically be routed to another region.
- **Geolocation routing policy**: If the user belongs to a particular location, you can use a geolocation policy. A geolocation routing policy routes traffic to a specific region.
- **Geoproximity routing policy**: Route traffic based on the geographic location of resources and, optionally, shift more or less traffic to a resource by applying a bias.
- **Latency routing policy**: When an application runs in several AWS Regions, route traffic to the Region that provides the lowest measured latency for that user location among the configured records.
- **Weighted routing policy**: A weighted routing policy can support A/B testing, controlled rollouts, or general traffic distribution when you want to send a certain amount of traffic to one region and increase this traffic as your trial proves more and more successful.

Route 53 health checks can be combined with routing policies to avoid unhealthy endpoints in supported configurations. Route 53 is designed as a highly available DNS service. DDoS mitigation should use layered controls appropriate to the application and threat model.

Once traffic passes through the DNS server, it will most often reach a load balancer, which distributes traffic across a cluster of servers. Let's learn some more about load balancers.

#### Applying a load balancer

Load balancers distribute network traffic across servers to improve concurrency, reliability, and application latency. They can be physical appliances, software, or managed services. Select a load balancer that suits the application's protocol, routing, scale, health-check, connection, security, and observability requirements. Two common categories are as follows:

- **Layer 4, or network, load balancer**: Layer 4 load balancing routes connections using transport and network information, such as IP addresses, ports, and protocols. It does not use HTTP-aware routing rules, which can reduce processing compared with Layer 7. Capacity and connection limits depend on the product and configuration.
- **Layer 7, or application, load balancer**: Layer 7 load balancing understands application protocols such as HTTP and can route using request attributes. Layer 7 is used in conjunction with HTTP requests. Routing decisions may use HTTP headers, the URI path, and the content type. It allows for more robust routing rules but requires additional request processing. Product capabilities determine how requests can be routed to containers, functions, or other targets.

Depending on the environment, you can choose hardware-based load balancers from F5 or Cisco. You can also select a software-based load balancer, such as NGINX.

AWS Elastic Load Balancing provides managed load balancers. An Application Load Balancer operates at Layer 7, while a Network Load Balancer operates at Layer 4.

A load balancer can improve availability by routing requests to healthy targets, but it is not a security control by itself. It can work with autoscaling to distribute traffic as capacity is added or removed. Let's examine how autoscaling can improve performance and availability.

#### Applying autoscaling

You learned about autoscaling in *Chapter 3*, *Principles of Solution Architecture Design*. You learned about predictive and reactive autoscaling in the Design for scale section. The concept of autoscaling became popular with the agility provided by cloud computing platforms. Cloud infrastructure allows you to quickly scale up or scale down your server fleet based on user or resource demand.

With a public cloud platform such as AWS, you can apply autoscaling at every layer of your architecture. You can scale the web server fleet based on the number of requests in the presentation layer, and scale the application layer based on the server's memory and CPU utilization. You can also perform scheduled scaling if you know the traffic pattern when the server load increases. At the database level, autoscaling is available for relational databases such as Amazon Aurora Serverless and Microsoft Azure SQL Database. A NoSQL database such as Amazon DynamoDB can be autoscaled based on throughput capacity.

For a server fleet, specify the desired, minimum, and maximum capacity according to workload and cost limits. The following figure shows an illustrative autoscaling configuration:

![Figure 9.6 – Autoscaling configuration](assets/fig_09_06.png)

*Figure 9.6 – Autoscaling configuration*

In the preceding auto-scaling configuration, if three web server instances are running, it can scale up to five instances if server CPU utilization exceeds 50% and toward two instances if it falls below 20%, subject to the policy's evaluation periods, warm-up, and cooldown behavior. If an instance becomes unhealthy under standard conditions, the total number of instances will fall below the desired capacity. In this case, the load balancer can stop routing new requests to the unhealthy target, while the autoscaling group replaces it to restore desired capacity.

Autoscaling needs guardrails because added capacity can increase cost or move the bottleneck to a database or external service. It is not DDoS protection and may increase cost during an attack. Use budgets, quotas, rate limits, WAF rules, and DDoS protections alongside scaling policies. You will learn more about these controls in *Chapter 10*, *Security Considerations*.

In this section, you learned about various networking components that can help improve application performance. You can optimize your application's network traffic based on your users' locations and application demand. Since mobile is becoming the go-to user interface for many applications, you should proactively monitor mobile app performance to improve the customer experience. Let's learn more about performance considerations for mobile apps next.

## Performance considerations for mobile applications

Mobile applications account for a large share of traffic on many digital platforms, so you should evaluate their performance on representative devices and network conditions. The following practices address load time, resource use, responsiveness, data handling, and testing:

- **Load times:** In mobile applications, load times are a critical factor that can either enhance user engagement or deter users. Quick, efficient load times are indispensable, especially since users often use applications on the go and require immediate responses. Some ways to enhance load times include optimizing image sizes, employing lazy loading for elements, and ensuring that the initially visible content loads promptly.
- **Resource use:** Limited resources, such as CPU, memory, and battery, are constrained in mobile devices. To ensure an app runs smoothly without draining the device's resources, developers need to prioritize minimizing their use. Strategies include using efficient algorithms, reducing memory leaks by properly managing memory allocation, and optimizing queries to fetch only the necessary data.
- **Responsive user interface (UI):** The UI should be intuitive and highly responsive, ensuring that user inputs yield immediate feedback. To achieve this, any computationally intensive process, such as data retrieval or image processing, should be executed in the background to prevent it from interfering with UI interactions. Using asynchronous programming and multithreading can keep the UI agile and responsive.
- **Network efficiency:** Considering the potential for unstable or slow network connections in mobile environments, an application should proficiently manage network requests. Implementing caching for infrequently updated data, optimizing API calls, and gracefully handling network failures by providing appropriate user feedback can significantly enhance user experience and app performance.
- **Battery use:** An app that excessively drains the battery will quickly fall out of favor with users. You should be mindful of optimizing processes and managing background tasks to minimize power consumption. Ensuring that GPS, Bluetooth, and other power-intensive processes are used judiciously and turned off when not needed is crucial.
- **Cross-platform compatibility:** With a multitude of devices, operating systems, and screen sizes, an app should maintain high performance across platforms. Using cross-platform development frameworks and thoroughly testing the app across diverse devices ensures a consistent and optimal user experience.
- **User experience (UX) design:** Ensuring a seamless, intuitive UX is central to any application's success. This involves crafting a user-friendly design, ensuring ease of navigation, and maintaining a logical flow throughout the app, ensuring users can perform their desired actions with minimal effort.
- **Data management:** Managing data efficiently by using local storage for frequently accessed data and ensuring smooth synchronization between local and remote data is essential to providing users with up-to-date information without compromising performance.
- Testing and quality assurance: Implementing rigorous testing protocols, including performance testing across various conditions and devices, ensures the app maintains optimal performance even under strain. Employing automated testing and continuous integration can help identify and rectify issues promptly during the development phase.

A high-performance mobile application combines user-centered design with disciplined engineering. Test the interface, load times, resource use, data synchronization, and network behavior across representative devices and conditions. The next section extends these performance principles to generative AI and agentic AI applications.

## Performance considerations for generative AI and agentic AI applications

Generative AI and agentic AI performance should be measured across the full request path, not only by the foundation model's speed. A user request may pass through an API layer, an application or agent runtime, a context builder, a retrieval layer, a cache, a foundation model API call, output validation, and response streaming. If any one of these steps is slow, the user experiences the whole feature as slow.

Agentic AI applications add performance complexity because a single user request may trigger multiple model calls, retrieval calls, tool calls, approval checks, and workflow state transitions. The user may not be waiting for a single answer; they may be waiting for a multi-step task to finish. This means you should measure task completion time, number of agent steps, tool-call latency, retry behavior, queue time, and escalation time.

Before you optimize the architecture, you should define the expected user experience. For example, a chatbot that answers a simple policy question may need a response within a few seconds, while an incident investigation agent may take longer because it retrieves runbooks, checks monitoring data, and calls operational tools. In both cases, you should separate interactive response time from full task completion time.

![Figure 9.7 – Generative AI and agentic AI performance path](assets/fig_09_07.png)

*Figure 9.7 – Generative AI and agentic AI performance path*

As shown in the preceding diagram, performance depends on the complete architecture around the model. Let's look at latency issues and mitigation options at each stage:

- **User request**: The flow starts when a user sends a request through a chat interface, workflow UI, or API call. Latency can begin here if the user interface performs too much client-side processing or waits for a synchronous response from a long-running workflow. You can improve the experience by validating inputs early, showing progress indicators, and moving long-running tasks into an asynchronous workflow.
- **API layer**: The API layer handles authentication, throttling, request validation, and routing. Latency can increase when identity checks, policy checks, or API gateway integrations are slow. You can mitigate this by keeping authentication flows efficient, caching low-risk authorization metadata where allowed, applying throttling before expensive processing, and routing requests to the correct runtime early.
- **Runtime**: The runtime may be a serverless function, containerized service, workflow engine, or agent runtime. This layer manages application logic, planning, state, and tool coordination. Latency can increase when the runtime performs too many sequential steps, repeatedly invokes tools, or maintains large state in memory. You can reduce this by parallelizing independent work, setting timeout limits, storing durable state outside the model, and limiting unnecessary agent loops.
- **Tool calls**: Tool calls often add unpredictable latency because the agent may depend on external APIs, SaaS systems, databases, ticketing platforms, or monitoring tools. You can mitigate this by using timeouts, retries with backoff, circuit breakers, idempotent operations, and parallel calls where safe. High-risk tool calls should also have approval workflows, but you should keep approval outside the critical path when the user only needs a recommendation.
- **Context builder**: The context builder assembles system instructions, user input, memory, retrieved content, and workflow state before the model call. Latency increases when the system sends too much context or performs too many preprocessing steps. You can improve performance by reducing prompt size, summarizing long history, filtering retrieved content by metadata, and keeping only task-relevant context.
- **Retrieval**: Retrieval latency comes from search, filtering, ranking, reranking, and permission checks across knowledge stores. Poor retrieval design can slow the system and still return weak context. You can mitigate this by using efficient indexes, metadata filters, hybrid search where useful, smaller candidate sets, precomputed embeddings, and retrieval evaluation to tune relevance.
- **Caching**: Caching helps reduce repeated work. You can cache stable policy text, common prompt sections, summaries, embeddings, retrieval results, and repeated responses where business rules allow it. The main risk is stale or unauthorized context. You should use cache expiration, permission-aware cache keys, and invalidation when source content changes.
- **Model API call**: The foundation model call includes model invocation, token processing, and output generation. Latency is affected by model size, prompt length, output length, region placement, throttling, and service limits. You can mitigate this by using the right model for the task, routing simple tasks to faster models, limiting maximum output length, using streaming, and keeping prompts concise.
- **Model routing**: Model routing improves performance by sending each request to the most suitable model. A classification task, formatting task, or simple summary may not need the most capable model. You can use smaller or faster models for low-complexity work and reserve larger models for complex reasoning, synthesis, or high-value decisions.
- **Response**: The response stage returns a streamed or final output to the user. Latency becomes visible when the application waits for the full answer before showing anything. You can improve perceived performance by streaming tokens, returning partial progress, separating recommendation from execution, and notifying the user when a long-running task completes.

As you design this architecture, define a latency budget for each stage. For example, a support chatbot may need a fast first response, while an incident investigation agent may need more time to gather evidence. The key is to avoid treating latency as one number. You should measure the full path and optimize the slowest stage that affects the user experience.

### Latency in multi-agent architecture

A multi-agent architecture can improve decision quality when different specialist agents need to work together, but it can also quickly increase latency. In a single-agent flow, one agent may retrieve context, call tools, and generate a response. In a multi-agent flow, the same request may pass through a coordinator, multiple specialist agents, shared memory, evaluation steps, conflict resolution, and human approval. Each extra step can add model latency, tool-call latency, queue time, and coordination overhead.

For example, an enterprise IT incident assistant may use one agent to inspect logs, another agent to review recent deployments, another agent to retrieve runbooks, and a coordinator agent to combine the findings. This can improve the quality of the recommendation because each agent focuses on a specific area. However, if each agent runs sequentially, the user may wait too long. As a solutions architect, you should identify which tasks can run in parallel and which tasks must wait for earlier results.

![Figure 9.8 – Multi-agent latency architecture](assets/fig_09_08.png)

*Figure 9.8 – Multi-agent latency architecture*

As shown in the preceding diagram, the coordinator receives the user request and fans out work to specialist agents. Each agent completes a focused task and returns evidence to the merge-and-evaluation step. This design can reduce latency when specialist agents run in parallel, but it can increase latency if they run sequentially or exchange too many messages. To keep the workflow responsive, you should minimize shared context, use timeouts and maximum turns, cache stable retrieval content, and route unresolved conflicts to a human instead of allowing long agent-to-agent loops.

The biggest latency risk in multi-agent systems is unnecessary conversation between agents. If agents repeatedly ask each other for clarification, review the same evidence, or debate without a clear stop rule, the workflow becomes slow and expensive. You should define clear agent roles, input and output contracts, maximum turns, timeout rules, and escalation paths. Each agent should know what it owns, what evidence it must return, and when it should stop.

Shared memory and context can also affect latency. If every agent receives the full conversation history, all retrieved documents, and all tool outputs, model calls become slower and more costly. A better approach is to pass only the context each agent needs. For example, a security agent may need identity logs and policy rules, while a reliability agent may need metrics, traces, and deployment history. Context filtering helps reduce latency and improves relevance.

You should also carefully design the coordinator. The coordinator should not become a bottleneck that serializes every action. In many cases, the coordinator should create the task plan, launch independent agents in parallel, collect results, and then perform a short merge or evaluation step. If agents disagree, the coordinator should escalate unresolved conflicts rather than allowing long agent-to-agent loops.

A practical multi-agent latency strategy includes parallel execution, bounded loops, context minimization, model routing, caching, and asynchronous workflows. Use faster models for classification, routing, and simple review. Use larger models only where deeper reasoning is required. Cache stable context such as policies, runbooks, and service ownership. For long-running workflows, stream progress to the user or return a task status instead of forcing the user to wait synchronously.

In production, you should monitor multi-agent latency at the step level. Track coordinator time, specialist agent time, model-call latency, retrieval latency, tool-call latency, queue time, number of agent turns, retry count, and total task completion time. This helps you understand whether latency comes from the model, tools, retrieval, workflow sequencing, or agent coordination. A multi-agent design is only useful when the additional coordination improves the outcome enough to justify the extra latency. Now let's look at performance controls.

### Performance controls for agentic AI applications

Performance controls help you keep generative AI, agentic AI, and multi-agent systems responsive as they move from prototype to production. You should not wait until users complain about slow responses before adding these controls. As a solutions architect, you should define where latency can occur, which steps must be synchronous, which steps can run in parallel, and which tasks should move to an asynchronous workflow.

- **Limit context size**: Large prompts, long conversation history, and too many retrieved documents increase model latency. You should send only the context required for the task. Use metadata filtering, ranking, reranking, and summarization to reduce unnecessary content before calling the model. In a multi-agent system, avoid sending the same full context to every specialist agent. A log analysis agent may need operational telemetry, while a risk agent may need policy and impact data. Smaller, role-specific context improves both latency and answer quality.
- **Use caching carefully**: Caching can reduce repeated work. You can cache stable retrieval results, frequently used summaries, system prompt sections, policy text, embeddings, and repeated responses, where business rules allow. Semantic caching can help when users ask similar questions with different wording. Prompt caching can help when many requests share the same long instruction block. For multi-agent workflows, caching shared evidence such as runbooks, service ownership, escalation paths, and policy summaries can prevent each agent from repeating the same retrieval work.
- **Route to the right model**: Not every request needs the largest model. Use smaller or faster models for classification, routing, formatting, simple summarization, and intent detection. Reserve larger models for complex reasoning, multi-document synthesis, or high-value workflows. In multi-agent architectures, you can also route different agents to different models. For example, a router agent may use a smaller model, while a planning or evaluation agent may use a more capable model when the decision requires deeper reasoning.
- **Parallelize safe work**: In agentic workflows, independent steps should not always run sequentially. For example, an incident agent can simultaneously retrieve a runbook, check recent deployments, and inspect monitoring signals. This reduces total task completion time. In a multi-agent design, specialist agents should run in parallel when their work does not depend on each other. The coordinator can then merge their outputs and resolve conflicts. Parallelism improves performance only when the merge step is clear and bounded.
- **Set timeouts and boundaries**: A slow tool, retrieval service, model call, or specialist agent should not block the whole workflow forever. Define timeout rules, retry limits, maximum agent steps, maximum agent-to-agent turns, and fallback behavior. If the agent cannot complete the task within the performance target, it should return a partial result, request clarification, escalate, or move the task to an asynchronous workflow. This is especially important in multi-agent systems because one slow agent can delay the entire response.
- **Stream progress**: For long responses or multi-step tasks, streaming improves perceived latency. The user can start reading the response or see progress while the system continues working. This is useful for document summarization, incident investigation, migration assessment, and complex customer support workflows. In multi-agent workflows, the coordinator can show progress such as "retrieving runbook," "checking logs," "reviewing policy," and "preparing recommendation." This keeps the user informed even when the full task takes longer.

These controls work best when you design them together. Context reduction lowers model latency, caching avoids repeated work, routing sends tasks to the right model, parallelism reduces wait time, boundaries prevent runaway workflows, and streaming improves the user experience. In multi-agent architecture, these controls are even more important because coordination can easily become the largest source of latency.

### Agentic AI application performance metrics

You need clear metrics to understand where performance issues occur in generative AI, agentic AI, and multi-agent systems. A single end-to-end response time metric is not enough because delays may come from retrieval, model inference, tool calls, workflow state, agent coordination, or human approval. As a solutions architect, you should instrument each stage so that teams can identify the real bottleneck and improve it without guessing.

- **Retrieval latency**: Measure how long it takes to search, filter, rank, rerank, and permission-check content. A strong foundation model cannot compensate for a slow or poorly tuned retrieval path. In enterprise systems, retrieval latency may increase when documents are stored across multiple repositories, when metadata is missing, or when permission filtering is applied late. You should monitor retrieval time separately from model time to tune indexes, filters, chunking, and ranking logic.
- **Time to first token**: This measures how quickly the user sees the first part of the model response. It is important for chat, support assistants, and interactive user experiences because users feel the system is faster when output starts quickly. Time to first token is affected by prompt size, model selection, request queuing, network latency, and provider throttling. Streaming can improve perceived performance, even when total completion time remains the same.
- **Total response time**: This measures the time from the user's request to the final answer. It includes API routing, runtime processing, retrieval, model inference, output validation, formatting, citation generation, and response delivery. You should track total response time by use case because a short policy answer and a long incident analysis should not have the same performance target. This metric helps you understand what the user actually experiences.
- **Tool-call latency**: Agentic AI systems often call APIs, databases, SaaS systems, workflow engines, ticketing systems, or monitoring tools. You should measure each tool call separately and identify slow dependencies. For example, an incident agent may appear slow because the monitoring API is slow, not because the model is slow. Tool-call latency should include request time, retries, throttling, authentication, and downstream service response time.
- **Task completion time**: For agentic workflows, the user may be waiting for a full task, not just one response. Measure the time needed to complete the entire workflow, including planning, retrieval, tool calls, retries, approvals, evaluation, escalation, and final response. In multi-agent systems, also measure coordinator time, specialist agent time, merge time, and conflict resolution time. This helps you understand whether the additional agent coordination is improving the outcome enough to justify the extra latency.
- **p95 and p99 latency**: Average latency is not enough. Tail latency indicates how slow the experience is for users with the worst response times. This is especially important when the architecture depends on external APIs, retrieval systems, model providers, or multi-step agent workflows. You should review latency at p95 and p99 for each critical stage, not only for the final response. A system may look healthy on average while a small but important group of users experience very slow responses.
- **Queue time and throttling rate**: Queue time shows how long requests wait before processing starts. Throttling rate indicates how often requests are slowed or rejected due to model, API, concurrency, or downstream service limits. These metrics are important when traffic increases or when multiple agents call the same model or tool simultaneously. If queue time increases during peak periods, you may need concurrency controls, request prioritization, model routing, or asynchronous processing.
- **Agent step count and loop count**: In agentic AI and multi-agent workflows, measure how many steps the system takes to complete a task. A rising step count may indicate poor planning, weak retrieval, unclear tool results, or agents debating too long. You should define the maximum number of steps and the maximum number of agent-to-agent turns. If the system often reaches those limits, the workflow needs better routing, clearer tool contracts, or human escalation.
- **Cache hit ratio**: Cache hit ratio tells you how often the system can reuse cached prompts, summaries, retrieval results, embeddings, or stable policy content. A healthy cache can reduce latency and the need for repeated processing. However, you should also monitor cache freshness and permission correctness. A fast cache is not useful if it returns stale or unauthorized context.

These metrics help you manage performance as an architecture concern, not as a model-only concern. When you measure each stage separately, you can decide whether to tune retrieval, reduce context, change model routing, parallelize agents, improve tool performance, or move long-running tasks into an asynchronous workflow. For production systems, these metrics should be visible in dashboards and reviewed during release, incident, and capacity planning.

## Performance testing

Performance testing evaluates whether a software application performs well under expected workloads. It focuses on assessing an application's stability, speed, responsiveness, and scalability under various conditions. In addition to functional testing, it determines how an application will react to different demand levels. The test is meaningful only when the workload, data, environment, and acceptance criteria are representative.

Poor performance can cause users to abandon an application, particularly during peak demand. Performance testing helps you identify capacity, latency, stability, and recovery limits before release.

For example, an e-commerce site preparing for a Black Friday sale should test expected and peak traffic, transaction completion, and failure behavior before the event.

### Types of performance testing

The following types of performance testing address different aspects of application behavior:

- **Load testing**: This type of testing focuses on understanding how a system behaves under expected real-world loads. It is the equivalent of testing a bridge by gradually adding weight until it carries the anticipated maximum number of vehicles. For example, if an e-commerce website expects 10,000 visitors during a holiday sale, load testing will simulate that many users to ensure the site performs smoothly under such conditions. Load testing checks whether an application meets its performance goals under expected and planned peak traffic. It simulates representative user actions and measures throughput, response time, error rate, and resource use against defined targets.
- **Stress testing**: Imagine cramming too many people into an elevator beyond its capacity to see whether it still operates or breaks down; that is the essence of stress testing. It is designed to push systems to their breaking point, ensuring that even in worst-case scenarios, failures do not lead to catastrophic results. Stress testing pushes a system beyond its expected peak load to find its capacity limits and observe how it behaves under overload. It checks error handling, stability, data integrity, and recovery after traffic subsides. For instance, a banking app might be stress-tested to see how it behaves when a million users try to log in simultaneously, far exceeding its regular traffic.
- **Endurance testing**: The question endurance testing answers is "Can the system run efficiently when subjected to an expected load for an extended period of time?" For example, a streaming service might be endurance-tested to ensure it can stream movies and shows to users continuously over a weekend without any degradation in quality or speed.
- **Spike testing**: In the real world, user traffic can be unpredictable. Spike testing is like observing how a power grid reacts when everyone suddenly turns on their air conditioners simultaneously during a heatwave. An example might be testing a news website during a major event, such as the Olympics, when a sudden influx of users may want to check results or updates.
- **Volume testing**: Here, the emphasis is on data. It is analogous to checking how well a library can organize and lend millions of books. For a database-driven application, volume testing might involve seeing how the system behaves when the database has billions of entries. A practical example is a global email service testing its system's responsiveness when searching through vast numbers of stored emails. Volume testing checks whether a system continues to meet its targets as stored data grows. Populate it with realistic datasets at current, forecast, and higher volumes, then run the same representative read, write, and search workloads at each size. Measure query latency, throughput, errors, storage use, and maintenance time, and verify data correctness.

Performance testing tools include Apache JMeter, OpenText LoadRunner, and WebLOAD. These tools can generate workload, but the test model, data, environment, and acceptance criteria determine whether the result is useful.

Performance testing should include API tests, browser-based user-journey tests, mobile network tests, database load tests, queue-depth tests, and model-inference tests when AI features are part of the path. For generative AI and agentic AI workloads, test both average and tail latency, as a small number of slow tool calls or long model responses can create a poor user experience.

Performance testing and performance monitoring are two critical aspects of ensuring an application's efficiency and reliability, but they serve different purposes throughout the development and deployment lifecycle. Performance testing is about identifying potential performance issues before they affect users, while performance monitoring is about keeping an eye on the system's performance and quickly reacting to any issues that occur after deployment. Let's learn more about performance monitoring in the next section.

## Managing performance monitoring

Performance monitoring is essential for identifying and proactively reducing end-user impact.

You should define your performance baseline and raise the alarm with the team in the event of a threshold breach; for example, a mobile application may have an agreed load-time target of 3 seconds at a defined percentile and measurement window. An alert may trigger a tested automated action to handle poorly performing components, such as adding nodes to a web application cluster to reduce the request load.

Modern monitoring should track service-level indicators such as p50, p90, p95, and p99 latency, error rate, saturation, queue depth, cache hit ratio, database wait time, and model inference duration. Percentile latency is important because averages can hide the experience of users who receive the slowest responses. For AI-enabled features, also monitor retrieval time, prompt size, time to first token, total generation time, tool-call duration, and workflow completion time.

Multiple monitoring tools measure application performance and overall infrastructure. You can use a third-party tool such as Splunk or the AWS-provided Amazon CloudWatch to collect application and infrastructure metrics when the required instrumentation and integrations are configured.

Monitoring solutions can be categorized into active monitoring and passive monitoring solutions:

- With active monitoring, you must simulate user activity and identify performance gaps up front. Application data and workload situations constantly change, requiring continuous proactive monitoring. Active monitoring works alongside passive monitoring by running known scenarios to replicate the user experience. You should run active monitoring across all development, test, and production environments to catch any issues before they reach users.
- Passive monitoring tries to identify unknown patterns in real time. For a web-based application, passive monitoring needs to collect essential metrics from the browser to identify potential performance issues. You can gather user metrics on geolocation, browser types, and device types to understand your application's user experience and geographic performance. Monitoring is all about data, including the ingestion, processing, and visualization of lots of data.

Performance always comes at a cost, and as a solution architect, you need to consider the trade-offs to take the right approach. For example, an organization's internal applications, such as the timesheet and HR programs, may not need as high a level of performance as external products, such as e-commerce applications. An application that deals with trading (for example) needs very high performance, which requires more investment. You should balance durability, consistency, cost, and performance to suit your application's needs. You will continue to learn about the various monitoring methods and tools in upcoming chapters and dive deep into monitoring and alerts in *Chapter 12*, *Operational Excellence Considerations*.

Tracking and improving performance are complex tasks that require collecting large amounts of data and analyzing patterns. An access pattern helps you make the right choice for performance optimization. Applying continuous active monitoring alongside passive monitoring helps you maintain consistent performance for your application.

## Summary

In this chapter, you examined the performance factors that shape application architecture: latency, throughput, concurrency, caching, and the trade-offs among compute, storage, database, and networking choices. You also considered mobile application performance, AI-enabled workloads, performance testing, and production monitoring.

For distributed and AI-enabled workloads, define latency budgets and measure the full request path. Use backpressure, queue-based scaling, appropriate compute and storage, caching, model routing, and step-level metrics where the workload requires them. Select optimizations according to measured requirements, and balance performance against cost, consistency, durability, and operational complexity.

In the next chapter, you will learn how to secure your application by applying authentication and authorization, which will help you to secure your data both at rest and in transit and ensure your application is protected from threats and attacks. You will also learn about compliance requirements and how to satisfy them when designing your application. You will learn about security audits, alerts, monitoring, and automation.

