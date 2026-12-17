# Chapter 6: Solution Architecture Design Patterns

Have you ever wondered how large enterprises design scalable systems? Before starting application development, solutions architects work across organizations and weigh multiple options to develop architecture designs to handle their business needs.

There are multiple ways to design a solution. A solutions architect needs to choose an approach based on user requirements and constraints such as cost, performance, scalability, and availability. In this chapter, you will learn about common solution architecture patterns, reference architectures, and how to apply them in real-world scenarios.

In the previous chapters, you learned about the principles of solution architecture design, cloud migration, and modern application foundations. In this chapter, you will apply that learning to common architecture patterns such as layered architecture, **software as a service** (**SaaS**) multitenancy, service-oriented architecture, **Representational State Transfer** (**REST**) **application programming interfaces** (**APIs**), caching, **Model-View-Controller** (**MVC**), **Domain-Driven Design** (**DDD**), resilience patterns, containers, database patterns, and Clean Architecture.

You will learn how each pattern helps you solve a specific architecture problem. You will also see how these patterns remain important when you design modern **cloud-native**, **generative AI**, and **agentic AI** systems. The chapter covers the following architecture design patterns and considerations:

- Building an n-tier layered architecture
- Creating a multi-tenant SaaS architecture
- Understanding service-oriented architecture
- RESTful web service architecture
- Building a cache-based architecture
- Model-view-controller architecture
- Applying domain-driven design
- Understanding the circuit breaker pattern
- Implementing the bulkhead pattern
- Creating a floating IP pattern
- Deploying an application with a container
- Database handling in application architecture
- Clean architecture
- Avoiding anti-patterns in solution architecture
- Applying architecture patterns to generative AI and agentic AI systems

By the end of this chapter, you will understand how to choose architecture patterns based on scalability, reliability, security, cost, team structure, and operational needs. You will also understand how the same patterns support newer workloads such as generative AI applications, retrieval systems, model gateways, and agentic AI workflows.

## Building an n-tier layered architecture

In n-tier architecture (also known as multitier architecture), you apply loosely coupled design principles to support scalability and elasticity. You divide product functions into layers such as presentation, business, database, and services so that each layer can be implemented and scaled independently.

An n-tier architecture can make it easier to adopt new technologies and organize development. The layered structure lets you add features within one layer while limiting changes to the others. Network, identity, and application controls can also isolate layers and reduce the effect of a compromise, although this protection depends on correctly designed boundaries and permissions. It can also improve performance and scalability. Troubleshooting becomes more focused because you can trace an issue to a particular layer.

The most common multilayer design is a three-tier architecture. *Figure 6.1* shows an example on AWS for a web application that supports activities such as ordering a T-shirt or reading and commenting on a blog.

![Figure 6.1 – Three-tier website architecture](assets/fig_06_01.png)

*Figure 6.1 – Three-tier website architecture*

As you can see in the preceding diagram, a user's request moves from the web layer to the application layer, which retrieves the required information from the database layer. The result then returns through the web layer to the user. Each layer has a separate responsibility and network boundary. Let's take a look at these layers in more detail.

### The web layer

The web layer is also known as the **presentation tier**. The web layer provides a **user interface** that helps the end user to interact with the application. The web layer is your user interface (in this case, the website page), where the user enters information or browses it. Web developers may build a presentation-tier user interface using technologies such as **HTML**, **CSS**, **Angular**, **React**, **JavaServer Pages** (**JSP**), and **Active Server Pages** (**ASP**). This tier collects user information and passes it to the application layer.

The web layer is user-facing, so organizations invest significant effort in the **user experience** (**UX**). Dedicated UX teams study how users interact with applications.

Also, the solutions architect must ensure the architecture design includes UX input and page load performance. The web and application layers must exchange information reliably to return the correct information to users within the expected timeframe, such as user login and profile loading.

Let's look at the application layer.

### The application layer

The application layer is also known as the **logic tier**, as this is the core of the product where all the business logic resides. The presentation tier collects user input and passes it to the logic tier to process it and produce a result. For example, on an e-commerce website such as Amazon, users can enter a date range on the website's order page to find their order summary. In return, the web layer passes the date range information to the application layer. The application layer processes user input to perform business logic, such as counting orders, summing amounts, and counting items purchased. This returns information to the web layer for rendering to the user.

Generally, in a three-tier architecture, all algorithms and complex logic reside in the application tier, including building a recommendation engine and showing personalized pages to users based on their browsing history. You may introduce additional logical layers, such as a domain layer or data-access layer, when the application's complexity justifies them. Here, **application complexity** means that the logic within a tier has become difficult to manage, rather than that the application already has too many layers. For example, an e-commerce application with pricing, discounts, and tax rules may benefit from a separate domain layer. If it accesses several databases or external data sources, a data-access layer can keep that logic out of the application layer. Add these layers only when the clearer separation justifies the extra complexity. Developers may choose to implement this layer in a server-side programming language, for example, C++, Java, .NET, or Node.js. The application layer is the center of system design and requires most of the design effort. Most of the application features depend on logic built at the application layer. The application layer performs logic on the data stored in the database layer. Let's look at the database layer in more detail.

### The database layer

The database layer, also known as the **data tier**, stores all the information related to user profiles and transactions. Essentially, it contains any data that needs to persist in the data tier. This information is sent back to the application layer for processing and eventually rendered to the user in the web layer. For example, suppose the user is logged in to a website with their ID and password. In that case, the application layer verifies the user credentials with information stored in the database. If the credentials match the stored information, the user is allowed to log in and access the website's authorized area.

The architect may choose to build a data tier using relational databases such as PostgreSQL, MariaDB, Oracle Database, MySQL, Microsoft SQL Server, Amazon Aurora, or Amazon RDS. The architect may add a **NoSQL** database such as Amazon DynamoDB, MongoDB, or Apache Cassandra.

The data tier is used to store transaction information and to hold user session information and application configuration. To reduce response time and handle more requests, the architect may add an in-memory cache in front of the database. The application checks the cache first and queries the database when the requested data is not there. memcached, Redis, and Valkey are common options. *Chapter 15*, *Data Engineering for Solution Architecture*, examines data architecture in more detail.

The data tier requires special attention regarding security. You must protect user information by applying data encryption at rest and in transit. In the *n*-tier layered architecture diagram, you will notice that each layer has its own auto-scaling configuration, allowing it to scale independently. Also, each layer has a **network boundary**, meaning access to one layer does not grant access to other layers. You will learn more about security considerations in *Chapter 10*.

The architect needs to decide on the number of tiers based on application complexity and user requirements. For example, you might add tiers, such as a data access layer for database logic, while keeping the data storage layer for the database engine. You can add more layers to reduce complexity by defining logical separation, which can help increase the application's overall maintainability, scalability, and performance.

## Creating a multi-tenant SaaS architecture

The previous section described a multitier application built for one organization. A multi-tenant architecture serves several customer organizations, or tenants, through a shared product while maintaining the required isolation between them.

A SaaS product often uses a multi-tenant architecture in which a shared software platform and infrastructure serve multiple organizations. Each tenant is isolated by its configuration, identity, and data even though the tenants use the same product. The data layer may use separate databases, separate tables, or shared tables, as explained next.

As multi-tenant SaaS providers are responsible for everything from infrastructure to application, SaaS-based products offload an organization's responsibilities for application maintenance and updates, as the SaaS provider takes care of them.

Each organization that purchases the SaaS product is considered a tenant. These tenants can customize their user interface via configuration, without code changes. As multiple customers share a common infrastructure, they benefit from economies of scale, which further lowers costs. Some well-known SaaS products include Salesforce, Jira Software, Slack, Google Workspace, and Amazon Connect.

As shown in the following architecture diagram, two organizations (tenants) use the same software and infrastructure. The SaaS vendor provides access to the application layer by allocating a unique tenant ID to each organization:

![Figure 6.2 – Multi-tenant SaaS architecture](assets/fig_06_02.png)

*Figure 6.2 – Multi-tenant SaaS architecture*

*Figure 6.2* shows how a SaaS application carries tenant identity through its layers. The presentation layer identifies the tenant and applies its user interface configuration, such as branding and available features. The application layer runs services or microservices that apply the tenant's business rules and configuration. These services may be shared across tenants; they do not need to run separately for each tenant. The data-access layer then uses the tenant identity to enforce one of the following data-isolation methods:

- **Database-level isolation**: Each tenant has a database associated with its tenant ID. The data-access layer routes each tenant's requests to the correct database. This model may be required by contractual, compliance, security, performance, or operational requirements, but it increases provisioning and management overhead.
- **Table-level isolation**: Tenants share a database but use separate tables or schemas. The data-access layer maps the tenant identity to the correct objects. This approach can provide more isolation than shared tables, but it can complicate schema changes, connection management, and operations at scale.
- **Row-level isolation**: Tenants share tables, and each tenant-owned row carries a tenant identifier. Every data-access path must enforce that identifier, preferably with defense-in-depth controls such as database row-level security where supported. This model can improve density, but an authorization or query error can expose data across tenants.

> **Note:** For enterprise customers, a careful assessment should be carried out to understand whether a SaaS solution fits them based on their unique features' requirements. This is because, often, a SaaS model has limited customization capabilities.
>
> The selection of isolation approaches is based on considerations around the organization's compliance, security, cost, and tenant contractual requirements.

When many users need the same capability, compare the cost of a SaaS subscription with the full cost of building and managing it yourself, including integration, identity, data migration, support, upgrades, customization, and exit costs. For organizations whose primary business is not software development, a SaaS product can let internal teams focus on the core business while the provider maintains the product.

Service-oriented architecture is a popular approach to designing and building applications, especially for organizations with unique, customized requirements. Let's learn more about it.

## Understanding service-oriented architecture

In **service-oriented architecture** (**SOA**), application components interact through a network protocol. Each service provides end-to-end functionality, such as retrieving an order history. Large systems use SOA to integrate business processes across applications and organizational boundaries.

In a global bank, a payment service may provide a shared payment-processing capability to the mobile banking app, card platform, and other internal systems. These applications use the service's contract to submit payments and check their status. The bank can change how the service validates or routes payments without requiring every connected application to change, as long as the contract remains stable. The service may own its implementation and data, but SOA does not require a separate database for every service. Data boundaries should follow business ownership, consistency, governance, and operational requirements. Shared databases can create coupling because one service can depend on another service's tables. Unnecessary database separation, however, can add distributed-transaction, reconciliation, and reporting complexity. The architect must choose the boundary rather than apply database-per-service mechanically.

SOA lets teams develop, deploy, operate, optimize, and scale services independently.

SOA also requires governance so that service teams follow consistent interface, deployment, and operational standards. As the number of services grows, teams need suitable tools and automation for monitoring, deployment, and scaling.

You can implement SOA with different messaging styles and protocols.

**Simple Object Access Protocol** (**SOAP**) relies on XML for data interchange and typically uses more formal messaging contracts. REST is common in lightweight mobile and web applications. This edition focuses on REST architecture.

### RESTful web service architecture

A RESTful web service can use different messaging formats, such as **JavaScript Object Notation** (**JSON**), plain text, HTML, and XML, whereas SOAP uses XML. REST is an architectural style for loosely coupled application design that commonly uses HTTP for data transmission.

JSON is a lightweight, language-independent format for data exchange. It represents data through objects, arrays, and key-value pairs that map easily to structures used by many programming languages.

RESTful web services apply a consistent set of operations to resources so that systems can communicate over the web without depending on previous interactions. The following principles use an e-commerce website as an example:

- **Stateless**: Every request from the client to the server must contain all the information the server needs to understand and process. Every client request includes all necessary information to fulfill it, and there is no need to maintain any session-related information on the server; it is managed entirely on the client side. Taking the example of an e-commerce website, each request from a client, such as viewing a product or adding it to the cart, must contain all the information needed for processing. If a user wants to view their cart, the request must include the user's ID or other relevant details so the server can identify the user and respond with the appropriate cart details.
- **Client-server architecture**: In this design, there are two distinct parts, the client and the server, which communicate with each other through a network. The client is responsible for managing the user interface and interacting with the user, and the server is responsible for the backend and data processing. They can evolve separately without affecting each other. The client (browser or app) handles user interactions, such as selecting products, while the server handles data retrieval, cart management, and checkout processing. They interact through HTTP requests and responses.
- **Uniform interface:** REST uses a consistent interface that helps decouple clients from servers. RESTful APIs use standard HTTP methods that correspond to **create, read, update, and delete** (**CRUD**) operations:
  - **GET**: This method is used to retrieve data from the server. For example, when a user wants to view a list of products on example.com, their browser sends a GET request to the server. The URL might look like [https://example.com/api/products](https://example.com/api/products), and the server responds with a list of products in a structured format such as `JSON` or `XML`.
  - **POST**: This method is used to create a new resource on the server. Suppose a user wants to add a new product to their shopping cart on example.com. They might fill out a form with the product details and click **Add to Cart**. This action would trigger a POST request to [https://example.com/api/cart](https://example.com/api/cart), including the product details in the request body. The server then processes this data and adds the new product to the user's cart.
  - **PUT**: This method updates an existing resource on the server. If the user wants to update the quantity of a product in their cart, a PUT request would be sent to a specific URL, such as [https://example.com/api/cart/{productId}](https://example.com/api/cart/{productId}). The request body would include the updated quantity, and the server would update the corresponding item in the user's cart.
  - **DELETE**: This method removes a resource from the server. For instance, if the user decides to remove a product from their cart, their browser would send a DELETE request to a URL like [https://example.com/api/cart/{productId}](https://example.com/api/cart/{productId}). The server would then remove the specified product from the cart.

By adhering to these standard methods, APIs provide a consistent way for developers to interact with web services, enabling them to perform basic operations on resources without needing to understand the underlying implementation details.

- **Resource-based**: In REST, everything is considered a resource, and each resource can be accessed via a specific **URL**. Resources are the key abstractions in REST, and a resource can represent a single object or a collection of objects. Resources such as products, users, orders, and cart items are all identified by URLs. For example, a specific product could be accessed at `www.amazon.com/products/{product_id}`.
- **Representation of resources**: Resources can be represented in different formats, such as `JSON`, `XML`, and `HTML`. Clients interact with resources by obtaining representations of them and manipulating these representations. When a client holds a representation of a resource, it has enough information to modify the resource on the server. The same product resource might be rendered differently for a web browser than for a mobile app.
- **Layered system**: The architecture allows for an intermediate layer (such as a load balancer or a cache layer) to be introduced without affecting how the client interacts with the server. Each layer can provide a specific set of functionalities, improving the system's scalability and maintainability. An e-commerce website can have various layers, such as load balancers, caching, and authentication. The client does not need to know about these layers. A request to view a product might pass through a cache layer to improve response time without the client's awareness.
- **Code on demand**: Servers can provide executable code to the client for execution in the client's context. This allows for part of the application logic to be shifted to the client. An e-commerce website could send JavaScript code to the client's browser to execute certain functionalities, such as client-side validation or enhancing interactivity in the user's browsing experience.

The RESTful architectural style uses standard HTTP methods, and by adhering to these principles, RESTful web services aim to be simple, scalable, and maintainable. Many modern web APIs are developed following the RESTful principles, using standard conventions to perform CRUD operations on resources. Let's learn about a reference architecture based on RESTful architecture.

### Building a RESTful e-commerce website architecture

An e-commerce website such as `www.amazon.com` has users worldwide and a vast catalog with millions of products. Each product has multiple images, reviews, and videos. Maintaining such an extensive catalog for a global user base is a very challenging task.

This reference architecture in AWS follows RESTful principles. The services are operating as independently as possible from each other:

![Figure 6.3 – RESTful architecture for an e-commerce website](assets/fig_06_03.png)

*Figure 6.3 – RESTful architecture for an e-commerce website*

*Figure 6.3* shows the following:

- When a user types a website address into the browser, the request reaches a DNS server. Amazon Route 53 routes the DNS request to the server hosting the web application.
- The user base is global, and users continue browsing for products to purchase as the website has an extensive product catalog with static images and videos. A content distribution network such as Amazon CloudFront caches and delivers static assets to users.
- The catalog contents, such as static product images and videos, and other application data, such as log files, are stored in Amazon S3.
- Users will browse the website from multiple devices; for example, they will add items to a cart from their mobile and then make a payment on a desktop. A persistent session store, such as DynamoDB, is required to handle user sessions. DynamoDB is a NoSQL database that does not require a fixed schema, making it a great storage option for product catalogs and attributes.
- Amazon ElastiCache is used as a caching layer for the product to reduce read and write operations on the database, providing high performance and reducing latency.
- A convenient search feature is vital for product sales and business success. For new AWS designs, you should consider services such as Amazon OpenSearch Service for search and analytics, Amazon Kendra for enterprise search, or Amazon Bedrock Knowledge Bases when the application needs **retrieval-augmented generation**.
- A recommendation capability can encourage users to buy additional products based on browsing history, past purchases, and current context. You can build this as a separate service that consumes clickstream and catalog data from Amazon S3, uses machine learning or generative AI to improve personalization, and exposes recommendations through a governed **API**.
- The e-commerce application can also have multiple layers and components that require frequent deployment. AWS Elastic Beanstalk handles the auto-provisioning of the infrastructure, deploys the application, handles the load by applying auto-scaling, and monitors the application.

You learned about RESTful architecture in this section. REST is still widely used for web and mobile applications, but many modern systems combine REST APIs with microservices and event-driven patterns. You will learn these patterns in detail in *Chapter 7*, *Cloud-Native Architecture Design Patterns*. Now, let's look at the cache-based architecture to improve latency.

## Building a cache-based architecture

Caching temporarily stores reusable data or files between a requester and a system of record. A well-designed cache can reduce response time, bandwidth, and backend load, but it also introduces freshness, invalidation, capacity, security, and failure considerations. You can cache at the web, application, data, and network layers.

Application caching commonly uses server RAM or an in-memory cache engine. A cache coupled to a local server is lost if that server fails. In a distributed environment, a dedicated caching layer can remain independent of the application lifecycle. When the application scales horizontally, each server should be able to access the shared caching layer.

*Figure 6.4* shows caching at several layers of solution architecture:

![Figure 6.4 – Caching at the architecture layers](assets/fig_06_04.png)

*Figure 6.4 – Caching at the architecture layers*

As shown in the preceding diagram, the following are the caching mechanisms at each layer of the architecture:

- **Client-side caching:** Client-side caching stores previously visited web content on devices such as mobile phones and desktop computers so that browsers can respond faster to subsequent requests. The `cache-control` HTTP header defines where content may be cached and how long it remains valid, a period known as the **time to live** (**TTL**). Cookies can also store information on the client device.
- **Internet DNS cache**: When a user types the website address over the Internet, a public DNS server looks up the IP address. Caching this DNS resolution information will reduce the website's load time. DNS information can be cached on a local server or in the browser after the first request, so subsequent requests to that website will be faster.
- **Web content caching**: Much of a request involves retrieving web content such as images, videos, and HTML pages. Caching these assets near the user's location can improve page-load time and reduce disk reads and server load. A **content delivery network** (**CDN**) provides edge locations where static content such as high-resolution images and videos can be cached. This is useful for read-heavy applications such as games, blogs, and e-commerce product catalog pages. User sessions also contain preference and state information; storing session data in a key-value store can help the application respond quickly.
- **Application caching**: At the application layer, caching can be used to store the results of complex, repeated requests, avoiding business logic calculations and database hits. Overall, it improves application performance and reduces the load on the database and infrastructure.
- **Database caching**: Application performance highly depends upon the speed and throughput provided by the database. Database caching significantly increases database throughput and reduces data retrieval latency. A database cache can be applied in front of any relational or non-relational database. Some database providers integrate caching, while applications handle local caching.

Consider a user shopping on a website such as `amazon.com`. The browser may reuse cached images and stylesheets, while a DNS cache may avoid another lookup for the website's address. A CDN can serve product images from a location near the user. The application may cache frequently requested results, such as product recommendations, and a database cache may hold popular product details to reduce repeated queries. At each layer, the architect must decide when to refresh cached information, for example, when a product's price or availability changes.

Redis and memcached are the most popular caching engines. While memcached is faster (it is suitable for low-structure data and stores data in a key-value format), Redis is a more persistent caching engine and is capable of handling complex data structures required for an application such as a gaming leaderboard; you will learn more details in the *Memcached, Redis OSS, and Valkey* section in this chapter. Let's learn about a few more caching design patterns.

### Cache distribution pattern in a three-tier web architecture

Conventional web hosting architecture follows a common three-tier web application model that divides the system into presentation, application, and persistence layers.

As shown in the following AWS architecture diagram, caching is applied at the web, application, and database layers:

![Figure 6.5 – Cache distribution pattern architecture](assets/fig_06_05.png)

*Figure 6.5 – Cache distribution pattern architecture*

In caching patterns, your goal is to try to hit the backend as little as possible. You can write an application that caches images, JavaScript, or even full pages to provide a better experience for your users. In the preceding diagram, caching is strategically implemented across various layers of the architecture:

- Amazon Route 53 caches DNS-to-IP mappings, simplifying domain management.
- Amazon S3 serves as the storage location for static content, including high-resolution images and videos.
- Amazon CloudFront offers edge caching for high-traffic content, utilizing `cache-control` headers to determine update frequency from the origin.
- Amazon DynamoDB is used as a session store, helping web applications manage user sessions through caching.
- Elastic Load Balancing evenly distributes traffic among the web server Auto Scaling groups.
- Amazon ElastiCache offers caching services for the application, effectively reducing the load on the database tier.

Typically, static content is cached, but there are scenarios where caching dynamic or unique content can improve application performance. The decision depends on specific usage patterns and demands.

Let's take a look at a more specific pattern.

### Rename distribution pattern

When using a CDN such as Amazon CloudFront, you store frequently used data at edge locations near users for faster performance. Often, you set the TTL in the CDN for your data, so the edge location will not query the server for updated data until the TTL expires. TTL is when an object is stored in a caching system before it is deleted or refreshed. You may have situations where you need to update CDN-cached content immediately, for example, if you need to correct an incorrect product description.

You cannot wait for the file's TTL to expire in such a situation. The **rename distribution pattern** helps you update the cache as soon as changes are published so that the user can get up-to-date information immediately. The following diagram shows this pattern with AWS:

![Figure 6.6 – Rename distribution pattern architecture](assets/fig_06_06.png)

*Figure 6.6 – Rename distribution pattern architecture*

As shown in *Figure 6.6*, using the rename distribution pattern with the cache distribution pattern helps to solve the update issue. With this pattern, instead of overwriting the file in the origin server and waiting for the TTL in CloudFront to expire, the server uploads the updated file with a new filename and then updates the web page with the new URL. When the user requests the original content, CloudFront must fetch it from the origin and cannot serve an obsolete file that is already cached.

However, you can invalidate the old file immediately, but that will cost more, so it is better to put a new version of the file for the CDN to pick up immediately. Again, you must update the URL in the application to pick up a new file, adding some overhead compared to the invalidation option. Let's decide based on your business requirements and budget.

You can use the proxy cache server instead of a CDN for a user base distributed across the country. Let's learn more about it in the next section.

### Cache proxy pattern

You can significantly improve your application's performance by adding a cache layer. In a cache proxy pattern, static or dynamic content is cached upstream of the web app server. As shown in the following architectural diagram, you have a caching layer in front of the web application cluster:

![Figure 6.7 – Cache proxy pattern architecture](assets/fig_06_07.png)

*Figure 6.7 – Cache proxy pattern architecture*

In *Figure 6.7*, the cache server delivers cache content. A few benefits of cache proxy patterns are as follows:

- Cache proxy patterns help you deliver content from the cache, so no modifications are needed at the web or application server level.
- They reduce the load of content generation for dynamic content.
- You can set up a cache at the browser level, such as in HTTP headers, URLs, cookies, and more. Alternatively, you can cache information in the cache layer if you do not want to store it at the browser level.

In the cache proxy pattern, you must maintain multiple copies of the cache to avoid a single point of failure. Sometimes, you may want to serve your static content from both the server and CDN, each requiring a different approach. Let's dive deep into this hybrid situation in the next section.

### Rewrite proxy pattern

Sometimes, you want to change the access destinations of static website content, such as images and videos, but you do not want to change the existing systems. You can achieve this by providing a proxy server using **rewrite proxy patterns**. To change the destination of static content to other storage, such as a content service or internet storage, you can use a proxy server in front of the web server fleet. As shown in the following architecture diagram, you have a proxy server in front of your application layer, which helps to change the content delivery destination without modifying the actual application:

![Figure 6.8 – Rewrite proxy pattern architecture](assets/fig_06_08.png)

*Figure 6.8 – Rewrite proxy pattern architecture*

As shown in *Figure 6.8*, place the proxy server in front of the currently running system to rewrite the proxy pattern. You can construct a proxy server using software such as Apache or NGINX. The following are the steps to build a rewrite proxy pattern, using AWS as the example:

1. Put a running proxy server on an EC2 instance, which can overwrite the content between the load balancer and the storage service, such as Amazon S3, which stores the static content.
2. Add proxy server rules to rewrite URLs within the content. These rules will help **Elastic Load Balancing** (**ELB**) point to a new location, as shown in *Figure 6.8*, which redirects the proxy server rule from [https://cdn/test.jpg](https://cdn/test.jpg) to `/test.jpg`. ELB is a service provided by AWS that automatically distributes incoming application traffic across multiple targets, such as Amazon EC2 servers, containers, and IP addresses.
3. As required, apply auto-scaling to the proxy servers by configuring the minimum and maximum numbers of proxy servers based on application load.

In this section on building a cache-based architecture, you learned how to handle the caching of static content distributed over the network. However, caching at the application layer is very important for improving application performance for the overall user experience. Let's learn more about the app caching pattern for handling dynamic user data delivery performance.

### App caching pattern

When applying caching to applications, you want to add a cache engine layer between your application servers and the database. The app caching pattern allows you to reduce database load, as the most frequent queries are served from the cache. The *app caching pattern* improves overall application and database performance.

As shown in the following diagram, you can see the caching layer applied between the application layer and the database layer in AWS:

![Figure 6.9 – App caching pattern architecture](assets/fig_06_09.png)

*Figure 6.9 – App caching pattern architecture*

As shown in *Figure 6.9*, you can use either **lazy caching** or **write-through** caching based on your data access pattern. In lazy caching, the cache engine checks whether the data is in the cache and, if not, retrieves it from the database and caches it to serve future requests. Lazy caching is also called the cache-aside pattern. In the write-through method, data is written to both the cache and the data store simultaneously. If the data is lost from the cache, it can be retrieved again from the database.

Choose lazy caching for read-heavy applications with acceptable stale data, and choose write-through caching for write-heavy operations that require immediate data consistency. For example, you can use lazy caching in a product catalog on an e-commerce website where product details are read frequently but updated less often. When a user accesses a product detail that is not in the cache, it is fetched from the database and stored in the cache for subsequent access, reducing database load. You might want to use write-through for a user review section on an e-commerce website, where user-generated reviews are instantly displayed on the product page. When a user submits a review, it is written to both the cache and the database simultaneously, ensuring that any subsequent read requests fetch the most current data.

Let's learn more about popular caching engines such as memcached, Redis OSS, and Valkey.

### Memcached, Redis OSS, and Valkey

**Memcached**, **Redis OSS**, and **Valkey** are common engines used for low-latency application caching. Memcached is often a good fit for simple key-value caching. Redis OSS and Valkey support richer data structures and can also support use cases such as session stores, queues, counters, leaderboards, and pub/sub patterns. When you use a managed cloud service such as Amazon ElastiCache, you should also consider serverless options, high availability, encryption, monitoring, engine support, upgrade lifecycle, and backup and restore capabilities, depending on the engine and deployment model you choose.

| Cache engine | Best fit |
| --- | --- |
| Memcached | Use memcached when you need a simple, high-throughput, in-memory key-value cache for flat objects, HTML fragments, API responses, or short-lived session data. |
| Redis OSS | Use Redis OSS when you need richer data structures, pub/sub, streams, counters, leaderboards, distributed locks, or persistence options along with low-latency caching. |
| Valkey | Use Valkey when you want an open source Redis-compatible engine for cache, session store, queue, or leaderboard use cases, especially where your managed cloud provider supports Valkey as a first-class engine. |

*Table 6.1 – Memcached, Redis OSS, and Valkey comparison*

If you need to decide which engine to use, start with the application access pattern. Use memcached when you need a simple, fast cache for flat objects and can tolerate cache loss. Use Redis OSS or Valkey when you need richer data structures, persistence options, replication, or broader application patterns. You should also consider cost, operational support, security controls, and whether your organization has a preference for a particular open source engine. Choose the engine based on access pattern, operational maturity, availability, persistence needs, licensing posture, cost, and the managed service features available on your cloud platform.

When implementing caching, it is essential to understand the validity of the data to be cached. If the **cache hit** rate is high, the data is available in the cache when required. For a higher cache hit ratio, offload the database by reducing direct queries, improving the overall application performance. A **cache miss** occurs when data is not present in the cache, increasing the load on the database. The cache is not a large data store, so you need to set the TTL and evict items as per your application's needs.

As you have seen in this section, applying caches has multiple benefits, including improved application performance, predictable performance, and reduced database costs.

Let's learn about another application-based architecture that demonstrates the principles of loose coupling and constraint handling: the MVC architecture.

## Model-view-controller architecture

MVC separates an application into three interconnected components: Model, View, and Controller. This separation supports modular development, testing, and maintenance. Let's explore these components in detail:

- **Model**: The Model represents the application's internal state, along with the rules, logic, and data that govern and manipulate it. The model does not depend on the View or Controller, meaning changes to the UI or business logic do not affect the data handling. It ensures that the application's data remains consistent across different parts of the application. Its responsibilities include:
  - **Managing data**: It contains all the data-related logic. Whether it is retrieving data from a database or an API, the model handles it.
  - **Implementing business rules**: Implements business logic, such as calculations or data transformations.
  - **Notifying of changes**: Informs associated Views and Controllers when data changes so they can update themselves accordingly.
- **View**: The View is the visual representation of the Model's data. It defines exactly how the application's data is presented to the user. The View automatically updates when the underlying Model data changes, ensuring the user always sees the most current data. Multiple Views can be created from the same Model data, allowing different representations (such as tables, charts, and detailed views). Its responsibilities include:
  - **Displaying data**: Takes the data from the model and presents it in a format that is easy to understand.
  - **Handling the UI:** Handles all UI logic of the application, including user input fields, buttons, and display screens.
- **Controller**: The Controller mediates between the Model and the View. It takes user input from the View, processes it (potentially updating the Model), and returns the output to the View. The controller ensures that the View and the Model are always in sync. It serves as a centralized handler for all user interactions, making their management more systematic and organized. Its responsibilities include:
  - **Handling user input**: Takes and interprets user commands, translating them into actions the model performs.
  - **Updating the model**: Modifies the data in the model by sending commands to it.
  - **Updating the view**: Changes what is presented in the view based on user input and model changes.

The following are the key advantages of applying the MVC pattern:

- **Separation of concerns**: By isolating the application's data, user interface, and control logic, MVC promotes modular development.
- **Reusability**: Components can be reused across different parts of an application or even different applications.
- **Maintainability**: It makes updating, testing, and debugging different parts of the application easier.
- **Flexibility**: Enables developers to change one part of the system without affecting others, such as changing the UI without altering the underlying data processing.

MVC separates data, user-interface logic, and request handling, which can make an application easier to test, maintain, and extend. The following online bookstore example shows how the pattern works.

### Applying MVC to an online bookstore

In an online bookstore, MVC separates book data, the user interface, and user input. The modules work as follows:

- **Model**: Managing the data related to books, authors, categories, customer reviews, and so on. Examples of operations are:
  - Retrieving details of a specific book
  - Updating the inventory after a purchase
  - Adding a new book to the catalog
- **View**: Displaying information to the user in a readable and interactive format. Examples of Views are:
  - **Book listing page**: Displays a list of books with their titles, covers, and prices.
  - **Book detail page**: Shows detailed information about a specific book, including author, description, reviews, and so on.
  - **Shopping cart page**: Allows users to view, add, or remove items from their shopping cart.
- **Controller**: Handling user interaction, updating the model as needed, and updating the View to reflect changes. Examples of actions are:
  - **Searching for a book**: The user enters a search term. The Controller queries the model for matching books and updates the View to display the results.
  - **Adding to cart**: The user clicks **Add to Cart**; the Controller updates the model to reflect the new item in the cart, and the View updates to show the new cart status.
  - **Checkout**: The user decides to purchase. The Controller processes the transaction, updates the model (including inventory), and redirects to a confirmation View.

The MVC pattern provides a clean separation of concerns, making it easier to extend, maintain, and test applications.

## Applying domain-driven design

**Domain-Driven Design** (**DDD**) is a methodology and set of practices aimed at understanding and solving complexity at the heart of software. This approach is used to design and model software based on the "domain," or the business's core logic and key concepts. Using a common language and dividing the system into clear contexts, DDD promotes a deep understanding of the problem space and leads to a design that accurately reflects the underlying business needs. It is particularly valuable in complex domains, where aligning the software closely with the real-world concepts it represents is vital.

Let's look at DDD using a concrete example. Consider a **Healthcare Management System** (**HMS**) that manages patient records, appointments, medical treatments, billing, insurance checks, and clinical communications. In this type of system, DDD helps you model business concepts clearly and avoid mixing unrelated responsibilities into a single large data model or service.

- **Domain**: A "domain" is a specific problem area that the software intends to address. The application logic revolves around the sphere of knowledge and activity. Understanding the domain is essential for creating a system that truly meets the needs of the business. In a hospital management system, patient management covers both outpatient and inpatient care. An outpatient visit may involve an appointment, recorded vital signs, lab tests and results, doctor's notes, medication, an insurance claim, an **explanation of benefits** (**EOB**), and payment. Inpatient care also involves admission, room assignments, doctors and support staff, medical and other supplies, treatment, discharge, and insurance. Understanding these workflows helps the architect define the system around how the hospital operates.
- **Ubiquitous Language**: A shared language between developers and non-technical stakeholders that describes the domain. This common language ensures that all team members understand the key terms and concepts in the same way, reducing misunderstandings and promoting clear communication for the HMS. It creates a shared language that both medical professionals and developers understand, such as **Patient**, **Appointment**, **Treatment**, and **Medical Staff**.
- **Bounded contexts**: In DDD, the application is divided into different bounded contexts, each representing a specific responsibility or functionality within the overall domain. A bounded context encapsulates all the terms, definitions, and logic for a specific part of the domain, and it is explicit about what lies within and beyond its boundaries. For example, the **Patient Management** bounded context handles patient records, personal information, medical history, and related data. An **Appointment Scheduling** bounded context includes managing appointments, scheduling, cancellations, and rescheduling, while the **Billing** bounded context includes processing payments, insurance, and invoices.
- **Entities**: These objects have a distinct identity that persists over time and across different states; for example, patients (with a unique ID) and medical staff (with unique credentials).
- **Value objects**: Objects that describe characteristics of a thing but have no conceptual identity. They are immutable and can be easily replaced. For example, **Address**, **Date of Birth**, and **Medical History** (as these do not have individual identities).
- **Aggregates**: An aggregate is a cluster of associated objects treated as a single unit for data changes. One entity within the aggregate is the root, and external references are restricted to this root to ensure integrity. For example, in an online healthcare management system, a medical appointment can be modeled as an aggregate. The aggregate might include entities and value objects such as **Patient** (who the appointment is for), **Medical Staff** (who will attend the patient), **Treatment Room** (where the appointment will take place), and **Time Slot** (when the appointment is scheduled). Here, the **Appointment** entity would be the **aggregate root**. Any changes to the **Patient**, **Medical Staff**, **Treatment Room**, or **Time Slot** related to a specific appointment would be made through the Appointment entity. This ensures that the appointment aggregate remains consistent and enforces all business rules governing medical appointments.
- **Repositories**: Used to retrieve aggregates from the underlying persistence layer. They provide an abstraction allowing the rest of the application to interact with the data store in a way consistent with the domain model. For example, the **Patient** repository is used to fetch and manage Patient entities, and the Appointment repository is used to retrieve and store Appointment aggregates.
- **Factories**: Factories encapsulate the logic for creating complex objects and aggregates. They ensure that an object or aggregate is created in a consistent and valid state. For example, the **Patient** factory creates a new **Patient** entity with a valid initial state, and the **Appointment** factory creates a new **Appointment** aggregate with the required details.
- **Services**: When an operation does not logically belong to a value object or entity, it can be defined as a service. Services are part of the domain model and contain business logic that operates on the domain's concepts. For example, in the **Billing** context, the billing service contains operations such as calculating total charges, applying insurance discounts, and generating invoices.
- **Domain events** capture that something significant has happened within the domain. They can trigger other activities within the system or in other systems. For example, an `appointment-scheduled` event, triggered when a new appointment is scheduled, may notify relevant staff members, and a `payment-processed` event, triggered after a successful payment, might initiate a `receipt-generation` process.
- **Anti-corruption layer**: This layer translates between different parts of the system that use different languages or models. It ensures that each model's integrity is maintained and inconsistencies are handled. If the Billing system must interact with an external third-party payment gateway, an anti-corruption layer could translate between the Billing domain model and the external system's model.

In this HMS, DDD ensures that complex domain logic is carefully modeled and organized. It encourages collaboration between healthcare professionals (domain experts) and developers to create a shared understanding and language.

The design aligns the software with healthcare operations by defining bounded contexts, entities, aggregates, and other DDD concepts for that domain.

This example shows how DDD can be an essential tool for crafting complex, well-structured systems by focusing on the core domain and facilitating collaboration among stakeholders.

Dependency handling is an important aspect when working in complex systems. Let's learn how to handle dependencies between different services via a **circuit breaker** to make sure an error in one service does not bring the entire system down.

## Understanding the circuit breaker pattern

It is common for a distributed system to make a call to other downstream services, and the call could fail or hang without a response. You will often see code that retries the failed call several times. The problem with a remote service is that it could take minutes or even hours to correct, and an immediate retry might result in another failure. As a result, end users wait longer to get an error response while your code retries several times. This retry function would consume the threads and potentially induce a cascading failure.

A circuit breaker pattern is about understanding the health of downstream dependencies. It detects when those dependencies are unhealthy and implements logic to gracefully fail requests until it detects that they are healthy again. The circuit breaker can be implemented using a persistence layer to monitor healthy and unhealthy requests over the past request interval. Consider a streaming platform whose home page calls a recommendation service. If that service repeatedly fails or times out, the circuit breaker opens so the home page can show a simpler set of titles without waiting for more failed calls.

If a defined percentage of requests exhibit unhealthy behavior over the past interval, or if the total count of exceptions, regardless of percentage, exceeds the threshold, the circuit is marked as open. In such a situation, all requests throw exceptions rather than integrate with the dependency for a defined timeout period. Once the timeout period has elapsed, a small percentage of requests attempt to integrate with the downstream dependency to detect when health has returned. Once a sufficient percentage of requests are healthy again over an interval, or no errors are observed, the circuit closes again, and all requests are allowed to integrate as usual.

The implementation decisions involve the state machine tracking/sharing the healthy/unhealthy request counts. The states of services can be maintained in DynamoDB, Redis/Memcached, or another low-latency persistence store.

Let's next turn to the bulkhead architectural pattern, which helps reduce dependencies between services and mitigates issues when a service encounters an error.

## Implementing the bulkhead pattern

**Bulkheads** are structural partitions used in ships to create individual watertight sections. The primary purpose is to contain the consequences of any breach in the ship's hull, thereby preventing water from spreading throughout the vessel in the event of damage. This design serves as a crucial safety measure, aiming to minimize the risk of the entire ship sinking if one area is compromised.

The same concept helps limit the scope of failure in the architecture of large systems, where you want to partition your system to decouple dependencies between services. The idea is that one failure should not cause the entire system to fail, as shown in the following diagram:

![Figure 6.10 – Bulkhead pattern](assets/fig_06_10.png)

*Figure 6.10 – Bulkhead pattern*

In the bulkhead pattern, it is better to isolate the application element in the pool for a service that has a high dependency, so if one fails, the others continue to serve upstream services. Service 3 is partitioned into two pools from a single service in *Figure 6.10*. Here, if Service 3 fails, the impact on either Service 1 or Service 2 depends on their dependence on the pool, but the entire system does not go down. The following are the significant points to consider when introducing the bulkhead pattern in your design, especially for the shared service model:

- Save part of the ship, meaning your application should not shut down due to the failure of a single service.
- Decide whether less efficient use of resources is okay. Performance issues in one partition should not affect the overall application.
- Pick a useful granularity. Make the service pools manageable and ensure they can handle the application load.
- Monitor the performance of each service partition and adhere to the **SLA**. Ensure all moving parts work together, and test the overall application when one service pool is down.

You should define a service partition for each business or technical requirement. You can use this pattern to prevent cascading failures in the application and isolate critical consumers from the standard consumer.

Often, legacy application servers have a configuration with hardcoded IP addresses or DNS names. Making any server change for modernization and upgrade requires changing and revalidating the application. In these cases, you want to keep the server address the same. In the next section, let's learn how to handle such a situation with a floating IP.

## Creating a floating IP pattern

Some legacy applications have strong dependencies on the server where they are deployed. Application configuration and code may include hardcoded DNS names, IP addresses, or interface references. This creates challenges during modernization because changing the server can require application changes, testing, and downtime.

To handle such a situation, you need to create a new server while keeping the same server IP address and DNS name. This can be achieved by moving the network interface from a problematic instance to the new server. The network interface is typically implemented via a **Network Interface Card** (**NIC**), which facilitates communication between servers over a network. It can be in the form of hardware or software. Moving the network interface means your new server now assumes the identity of the old server. Your application can live with the same DNS and IP address. It also allows easy rollback by moving the network interface to the original instance.

The public cloud can help in these situations by providing services such as Elastic IP addresses and Elastic Network Interfaces on AWS. If an instance fails and you need to move traffic to another instance with the same public IP address, you can move the Elastic IP address. If you need to move public and private addresses together, you can use an elastic network interface, as shown in the following architecture diagram:

![Figure 6.11 – Floating IP and interface pattern](assets/fig_06_11.png)

*Figure 6.11 – Floating IP and interface pattern*

This pattern is useful when you must support a legacy dependency during migration or modernization. However, you should treat it as a compatibility pattern rather than the preferred design for new applications. For new cloud-native systems, you should usually rely on load balancers, DNS routing, health checks, service discovery, multi-AZ deployment, and automated failover instead of binding an application to a single movable IP address.

So far, you have learned about multiple architectural patterns in which applications are deployed on virtual machines. However, you may need help using a virtual machine in many cases. To further optimize your usage, you can deploy your application in containers. Containers are most suitable for microservice deployment. Let's learn more about container-based deployment in the next section.

## Deploying an application with a container

As many programming languages are invented and technologies evolve, new challenges arise. Different application stacks require different hardware and software deployment environments. Often, there is a need to run applications across different platforms and migrate between them. Solutions require something that can run anything everywhere and that is consistent, lightweight, and portable.

Just as shipping containers standardize the transport of freight goods, software containers standardize the transport of applications. Docker creates a container that includes everything a software application would need to run, such as its filesystem structure, daemons, libraries, and application dependencies.

Containers provide isolation for software within its respective development and staging environments. This isolation is essential because it prevents conflicts when multiple teams run various software applications on the same underlying infrastructure.

**VMs** are isolated at the operating system level, and containers are isolated at the kernel level. This isolation allows several applications to run on a single-host operating system and yet still have their filesystem, storage, RAM, libraries, and, mostly, their own view of the system:

![Figure 6.12 – Virtual machines and containers for application deployment](assets/fig_06_12.png)

*Figure 6.12 – Virtual machines and containers for application deployment*

As shown in *Figure 6.12*, containers deploy multiple applications in a single virtual machine. Each application has its own runtime environment, so you can run multiple applications while keeping the same number of servers. Containers share a machine's operating system kernel. They offer advantages such as quick startup times and efficient use of computing resources, such as RAM. Container images are built from filesystem layers, and they can share common files. This shared-resource approach reduces disk usage and speeds up container image downloads.

Let's look at why containers are becoming more popular, along with their benefits.

### The benefits of containers

These questions are often asked when it comes to containers:

- Why do we need containers when we have instances?
- Don't instances already provide us with isolation from the underlying hardware?

While the preceding questions are valid, several benefits accrue from using a system such as Docker. One of the key benefits of Docker is that it allows you to fully utilize your virtual machine resources by hosting multiple applications (on distinct ports) in the same instance.

Docker uses certain features of the Linux kernel, namely kernel namespaces and groups, to achieve complete isolation between Docker processes, as indicated in the following architecture diagram:

![Figure 6.13 – Container layer in application infrastructure](assets/fig_06_13.png)

*Figure 6.13 – Container layer in application infrastructure*

As shown in *Figure 6.13*, it is possible to run two or more applications that require different versions of the Java runtime on the same machine because each Docker container has its own version of Java and associated libraries installed. In turn, the container layer in the application infrastructure makes it easier to decompose your applications into microservices that can run side by side on the same instance. Containers have the following benefits:

- **Portable runtime application environment**: Containers provide platform-independent capabilities, where you build your application once and deploy it anywhere, regardless of the underlying operating system.
- **Faster development and deployment cycles**: Modify the application and run it anywhere with a quick boot time, typically within seconds.
- **Package dependencies and application in a single artifact**: Package the code, library, and dependencies together to run the application on any operating system.
- **Run different application versions**: Applications with different dependencies run simultaneously on a single server.
- **Everything can be automated**: Container management and deployment are handled through scripting, which helps reduce costs and the risk of human error.
- **Better resource utilization**: Containers enable efficient scaling and high availability, allowing multiple copies of the same microservice container to be deployed across servers for your application.
- **Easy to manage the security aspect**: Containers are platform-specific rather than application-specific.

Container deployment is widely used because of these benefits. There are several ways to orchestrate containers. Let's look at container deployment in more detail.

### Container deployment

Complex applications with multiple microservices can be quickly deployed using container deployment. The container makes building and deploying the application more manageable because the environment is the same. Build the container in development mode, push it to the test environment, and then release it to production. For hybrid cloud environments, container deployment is very useful. Containers make it easier to maintain consistent environments across microservices. Since microservices are not always resource-intensive, they can be deployed together in a single instance to reduce costs.

Sometimes, customers have short workflows that require a temporary environment setup. Those environments may be queue systems or continuous integration jobs that do not always use server resources efficiently. Container orchestration services such as Docker and Kubernetes can serve as a workaround, allowing users to push and pop containers onto the instance.

Docker helped popularize the container image format and developer workflow, while Kubernetes became a common orchestration platform for scheduling, scaling, networking, and managing containers. In production, many enterprises use managed services such as **Amazon Elastic Container Service** (**ECS**), **Amazon Elastic Kubernetes Service** (**EKS**), **Azure Kubernetes Service** (**AKS**), or **Google Kubernetes Engine** (**GKE**) to reduce the operational burden. You should still design for security, secrets management, observability, network policy, resource limits, and the upgrade lifecycle.

Containers help enterprises create more cloud-native workloads, especially when teams need consistent deployment across development, test, production, hybrid cloud, and multi-cloud environments. They are also useful for AI workloads in which model-serving components, embedding services, evaluation workers, or integration adapters require consistent packaging and repeatable deployment.

The following diagram shows container management using **Amazon ECS**, which provides a managed orchestration service to automate container scheduling, scaling, and operations:

![Figure 6.14 – Container deployment architecture](assets/fig_06_14.png)

*Figure 6.14 – Container deployment architecture*

In *Figure 6.14*, multiple containers are deployed on a single Amazon EC2 virtual machine managed through Amazon ECS, which facilitates agent communication and cluster management. All user requests are distributed across the containers via a load balancer. Similarly, AWS provides Amazon EKS to manage containers using Kubernetes.

Containers are a broad topic, and as a solutions architect, you must be familiar with all the available options. This section provides an overview of containers. However, you will need to dive further if you utilize containers for your microservice deployment. Let's look at container-based architecture in the next section.

### Building container-based architecture

As you learned in the previous section, containerization helps create environments for repeatable and scalable applications. To start adopting containers, you need to identify a pilot workload to manage with container orchestration. You can take existing microservice components and deploy them in containers. After identifying gaps and operational needs, you can define a migration strategy to move your workload to containers.

Container migrations can be challenging if your applications were not originally designed to operate in a containerized environment. This is because many applications typically store files locally and rely on stateful sessions. When migrating to containers, it is essential to address these specific requirements and ensure your applications function smoothly in the container environment.

You can choose among container platforms such as Docker, OpenShift, and Kubernetes. Kubernetes is a widely used open-source container orchestrator. Public cloud vendors such as AWS provide platforms for managing containers, such as Amazon ECS for Docker and Amazon EKS for Kubernetes. These cloud services provide a *control plane* to choose among compute options, including self-managed nodes, managed nodes, or serverless options with AWS Fargate. The control plane serves as the central management interface, enabling the orchestration and operational oversight of containerized applications and their resources. If you are utilizing Amazon EKS to deploy a microservices-based application, the Kubernetes control plane, managed by AWS, takes care of orchestrating container deployments, managing state, and maintaining desired configurations. This setup allows you to focus on application development rather than managing infrastructure.

The following architecture diagram shows how to run a stateful service on Amazon EKS in your programming language of choice, such as Java or .NET. Given the architecture, you can manage session state in Redis.

![Figure 6.15 – Deploying a stateful application on a container](assets/fig_06_15.png)

*Figure 6.15 – Deploying a stateful application on a container*

As shown in *Figure 6.15*, the container-based architecture comprises several key components:

- An Amazon VPC with specific subnets:
  - **Public subnet**: Hosts the load balancer.
  - **Private subnets**: Used for deploying the application and database.
- An Application Load Balancer provides access to the website hosted within the containers.
- An Amazon EKS cluster featuring a managed node group within Kubernetes. These nodes are responsible for running multiple application containers.
- An Amazon ElastiCache Redis database is utilized to store user session state.

This architecture enables application scalability by storing user sessions in a Redis database. However, please note that implementing this solution may require modifications to the application code, which may not be feasible in certain scenarios.

Now, you have learned about various architecture patterns focusing on application development. Data is an integral part of any architectural design, and most architecture revolves around collecting, storing, and processing data for visualization. In the next section, let's learn more about handling data in application architecture.

## Database handling in application architecture

Data is always central to any application development, and scaling data has always been challenging. Handling data efficiently improves application latency and performance. In the earlier section, *Building a cache-based architecture*, you learned how to handle frequently queried data by putting a cache in front of your database under the app caching pattern. You can put either memcached or Redis in front of your database, reducing database hits and improving latency.

In application deployment, as your application's user base grows, you need to handle more data with your relational database. You need to add more storage or scale the database server vertically by increasing memory and CPU. Often, horizontal scaling is more complex for relational databases. If your application is read-heavy, you can achieve horizontal scaling by creating a read replica. Route all read requests to database read replicas while keeping the master database node to serve write and update requests. Because a read replica uses asynchronous replication, it can introduce some lag time. You should choose the read replica option if your application can tolerate some milliseconds of latency. You can use read replicas to offload reporting.

You can use database sharding to create a multi-master relational database and implement horizontal scaling. The sharding technique is used to improve writing performance with multiple database servers. The database is structured and segmented into identical sections, with appropriate table columns serving as keys for distributing the writing processes.

As demonstrated in the following architecture diagram, the customer database can be divided into multiple shards:

![Figure 6.16 – Relational database sharding](assets/fig_06_16.png)

*Figure 6.16 – Relational database sharding*

As shown in *Figure 6.16*, without shards, all data resides in a single partition; for example, the first names of all users are in a single database. With sharding, data is split into large chunks called shards. For example, all users' first names from A to I are in one database, from J to R in another, and from S to Z in a third. In many circumstances, sharding provides higher performance and improved operational efficiency.

Utilizing Amazon RDS for sharding backend databases involves installing sharding software, such as MySQL, along with a Spider storage engine on an Amazon EC2 instance. Subsequently, you can begin by setting up multiple RDS databases and employing them as backend databases for sharding.

However, what if your master database instance goes down? In that case, you need to maintain high availability for your database. Let's take a closer look at the high-availability database pattern.

### High-availability database pattern

To ensure high availability for your application, it is critical to keep your database up and running at all times. As horizontal scaling is not a straightforward option in relational databases, it creates additional challenges. To achieve high database availability, you can have a **standby replica** of the master database instance, as shown in the following diagram:

![Figure 6.17 – High-availability database pattern](assets/fig_06_17.png)

*Figure 6.17 – High-availability database pattern*

As shown in *Figure 6.17*, your application server switches over to the standby instance if the primary instance goes down. A read replica takes the load off the primary instance to handle latency. The primary and standby are located in different availability zones, so your application will remain up even if an entire availability zone is down. This architecture also helps achieve zero downtime, which may occur during the database maintenance window. When a primary instance is down for maintenance, the application can fail over to a secondary standby instance and continue serving user requests.

For disaster recovery, define the database backup and archival strategy according to the application's **recovery point objective** (**RPO**) and **recovery time objective** (**RTO**). *Chapter 11*, *Architectural Reliability Considerations*, examines RPOs and RTOs in detail.

If your RPO is 30 minutes, it means your organization can tolerate only 30 minutes of data loss. In that case, you should take a backup every half an hour. While storing the backup, you need to determine how long the data can be stored for customer query purposes. You can store data for 6 months as an active backup, then in an archival store per the compliance requirement.

Consider how quickly you need to access your backup and determine the appropriate network connection type to meet your backup and recovery requirements per the company's RTO.

For example, if your company's RTO is 60 minutes, you should have sufficient network bandwidth to retrieve and restore your backup within that time. Also, define whether you are backing up snapshots of complete systems or volumes attached to systems.

You may also need to classify your data, for example, if it has customer-sensitive information such as email, addresses, personally identifiable information, and more. It would be best if you defined the data encryption strategy accordingly. You will learn more about data security in *Chapter 10*, *Security Considerations*.

Depending on your application's growth and complexity, consider migrating from a **relational database management system** (**RDBMS**) to a NoSQL database. NoSQL can provide greater scalability, management, performance, and reliability than many relational databases. However, migrating from an RDBMS to NoSQL can be time-consuming and labor-intensive.

There is a lot of data to process in any application, such as clickstream data, application log data, rating and review data, social media data, and more. Analyzing these datasets and gaining insights can help you grow your organization exponentially. *Chapter 15*, *Data Engineering for Solution Architecture*, will teach you more about these use cases and patterns.

Now, let's learn about building a maintainable system using clean architecture.

## Clean architecture

Clean architecture, also known as **Hexagonal Architecture** or **Ports and Adapters**, is an architectural pattern used in designing business applications. Robert C. Martin proposed it, and it emphasizes the separation of concerns, maintainability, and testability. Clean architecture aims to create a flexible, adaptable, and maintainable system over time.

Clean architecture divides your application into five key components; let's understand them through the example of an online bookstore:

- **Entities (innermost layer)**: Entities are the business objects that encapsulate the core business rules. They are independent of any specific technology, database, or framework. Entities represent the "things" in the system and what they can do. In an online bookstore, a Book entity might have properties such as title, author, and price, as well as methods to check availability or apply discounts.
- **Use cases**: Use cases contain the application-specific rules and define how the entities interact to fulfill specific scenarios or user stories. They coordinate the flow of data and actions between entities and external interfaces. They are also technology-agnostic, focusing only on business logic. The checkout use case might involve validating the shopping cart, applying discounts, calculating shipping costs, and processing payment.
- **Interfaces (ports)**: Interfaces define contracts for how different layers of the system interact. They create a boundary that separates the inner layers (entities and use cases) from the outer layers (adapters, frameworks, and drivers). This separation enables flexibility and maintainability. There might be an interface for payment processing that defines methods such as processing payments and refunds.
- **Adapters**: Implement interfaces and translate between the inner and outer layers. They allow the application to interact with external components such as databases, APIs, and third-party libraries. Adapters allow the core logic to remain isolated from technological changes or external dependencies. A database adapter might implement a data access interface to handle interaction with a specific database technology.
- **Frameworks and drivers (outermost layer)**: This layer comprises all the technical details and tools used to build the application. It includes web servers, databases, UI frameworks, third-party libraries, and so on. This layer interacts with the adapters to connect the core application to the outside world. This could include implementing a RESTful API using a specific web framework, setting up a connection to an **SQL** database, or integrating with a third-party payment gateway.

In clean architecture, each layer is independent of the others, allowing changes in one layer without affecting the others. You can switch databases, change the UI framework, or modify business logic without causing ripple effects throughout the system. Since your architecture has well-defined interfaces, it is easier to create mocks or stubs for testing. Core business logic can be tested independently from databases, UI, or other external dependencies.

When using clean architecture, avoid over-engineering. For simple or small projects, the complexity and overhead of clean architecture may be excessive. It requires careful consideration of whether the benefits outweigh the increased complexity and development time.

Clean architecture provides a flexible foundation for software that must adapt to changing technologies and requirements. It is also useful for generative AI and agentic AI systems because it lets you keep business rules, policy checks, tool contracts, and evaluation logic separate from model providers, prompts, vector databases, and API frameworks. This separation helps you change models, retrieval stores, or user interfaces without rewriting the core business flow.

Now, you have learned about various architectural patterns and best practices. Let's learn about key anti-patterns that you should be careful of when designing application architecture.

## Avoiding anti-patterns in solution architecture

In this chapter, you have learned several ways to design solution architecture with established patterns. Time pressure or resource constraints can still lead teams toward the following anti-patterns:

- **Scaling**: In an anti-pattern, scaling is handled reactively and manually. When application servers reach capacity and have no resources left, users experience disruptions in accessing the application. It is only when users start reporting issues that the administrator becomes aware of the problem. The admin then initiates the process of launching a new server instance to alleviate the load on existing servers. However, there is a drawback to this approach, as there is typically a delay of a few minutes between the instance launches and their actual availability. During this intervening period, users experience service interruptions and are unable to access the application. You should take a proactive approach and use auto-scaling to add processing power when servers reach a certain threshold, such as `60% CPU` or `60%` `memory utilization`.
- **Missing automation:** When application servers crash, the admin manually launches and configures the new server, and notifies users. Automating the detection of unhealthy resources and the launch of replacement resources can streamline operations. Furthermore, it is possible to implement automated notifications when such resource changes occur.
- **Long-lived servers and hardcoded IP addresses:** Over time, server configurations can become inconsistent, leading to inefficient resource allocation, with some resources running when they are not needed. It would help if you kept all servers identical and could switch to a new IP address. You should automatically terminate any unused resources.
- **Tightly coupled monoliths:** All layers of the architecture, including web, application, and data layers, are tightly coupled and server-dependent. If one server crashes, it brings down the entire application. Keep the application and web layers independent by adding a load balancer in between. If one of the application servers becomes unavailable, the load balancer automatically redirects all traffic to the remaining healthy servers.
- **Server-bound applications:** The servers communicate directly with each other. User authentication and sessions are stored locally on the server, and all static files are served from the local server. You should create a service-oriented RESTful architecture in which services communicate with each other using a standard protocol such as HTTP. User authentication and sessions should be stored in low-latency distributed storage to scale the application horizontally. The static asset should be stored in centralized object storage decoupled from the server.
- **One database for every workload:** You use a relational database for all needs, which introduces performance and latency issues. You should use the right storage for the right need, such as the following:
  - NoSQL to store the user session
  - Cache data storage for low-latency data availability
  - Data warehouse for reporting needs
  - Relational database for transactional data
- **Single points of failure:** A single database instance to serve the application. Whenever feasible, remove single points of failure from your architecture. Establish a secondary server (standby) and replicate the data. In the event of a primary database server failure, the secondary server can take over the workload.
- **Uncached static content:** Consider using a CDN to cache heavy content near users, which helps improve page latency and reduce page load time.
- **Excessive access:** Server, API, data, or AI tool access without a fine-grained security policy. You should always apply the **principle of least privilege**, which means starting with no access and granting only the permissions required by the user, service, or agent workflow.
- **Direct AI tool access:** In generative and agentic AI systems, connecting the model directly to tools, databases, or enterprise APIs without a **control plane** can lead to unsafe actions, data leakage, **prompt injection**, and limited auditability. Place tool access behind approved APIs, policy checks, human approval workflows, logging, evaluation, and monitoring.

The preceding points provide some of the most common anti-patterns. Throughout this book, you will learn the best practices for avoiding them in solution design. Now, let's take a peek at how these foundational architecture patterns can help to build an Agentic AI system.

## Applying architecture patterns to generative AI and agentic AI systems

After learning the core architectural patterns in this chapter, you can now see how they apply to newer application designs, such as generative and agentic AI systems. The basic architecture principles remain the same. You still need clear boundaries, controlled integration, resilience, observability, security, and operational discipline. The model is only one part of the solution.

You still need to design how users submit requests, how context is retrieved, how tools are called, how decisions are approved, how failures are handled, and how the system is monitored in production.

As you learned in *Chapter 4* on agentic AI architecture principles, a modern AI solution is still an application architecture. It may include a model gateway, prompt and policy service, retrieval layer, memory service, tool gateway, workflow engine, evaluation service, audit log, and user experience layer. These components require the same architectural discipline that you apply to any enterprise system. For example, if you want to replace one model with another, you should be able to do that through the model gateway without rewriting the user interface or changing every business workflow. If you want to update a policy rule, you should be able to do that in the policy service without changing the agent's reasoning flow.

Layered architecture helps you separate the user experience from the control plane, agent runtime, knowledge layer, tool integration layer, and operations layer. This separation makes the system easier to test, secure, and improve. Domain-driven design helps you define clear business boundaries. In a customer support scenario, you may have separate domains for customers, cases, refunds, orders, approvals, and compliance. Each domain has its own rules, data ownership, and integration needs. A refund agent should not directly change customer records, approve a high-value refund, or update financial systems without following the correct domain rules.

For example, a customer support agent may use retrieval to find policy documents, call approved **customer relationship management** (**CRM**) APIs, summarize a case, and route a refund request for approval. The retrieval layer provides trusted policy content. The tool gateway controls which APIs the agent can call. The workflow engine manages state and approval steps. The audit log records the user request, retrieved evidence, tool calls, policy checks, and outcome. This design helps the organization explain what happened, why a recommendation was made, and who approved the final action.

Resilience patterns are also important for AI systems. You can use circuit breakers to stop repeated calls to a slow model, an unavailable vector database, or a failing enterprise API. You can use bulkhead patterns to isolate high-risk or high-cost workflows from normal user traffic. For example, a banking assistant that summarizes account information should not be affected by a separate fraud-investigation workflow that invokes multiple internal tools. You can also use retry limits, timeout rules, fallback responses, and escalation paths to prevent the agent from getting stuck in repeated reasoning or unsafe tool calls.

Caching and memory patterns also need careful design. You may cache frequently used policy documents, product information, embeddings, or model responses to reduce latency and cost. However, you should not cache sensitive customer data without retention rules, encryption, and access control. Memory should be treated as a governed application state, not as an unlimited store of everything the user or agent has seen. You need to decide what the system remembers, how long it remembers it, who can access it, and when it must be deleted.

This is why architecture patterns remain important in the generative AI age. The model can help generate responses, plans, or summaries, but the architecture controls data access, state, tool permissions, retries, observability, cost, safety, and human approval. As a solutions architect, you should treat AI components as part of a governed enterprise system, not as a replacement for sound design. In *Chapter 8*, *Agentic AI Application Design Patterns*, you will go deeper into fully agentic AI application design and learn how these patterns apply to agent workflows, tool use, memory, governance, and operations.

## Summary

As you learned in this chapter, architecture patterns help you design systems that are easier to scale, secure, operate, and change. You started with n-tier layered architecture and learned how separating the web, application, and database layers helps you scale and protect each part of the system independently.

You then learned how multi-tenant SaaS architecture supports shared platforms while keeping tenant identity, configuration, and data isolated. You also learned how SOA and RESTful APIs help separate business capabilities, integrate systems, and reduce coupling across components. *Chapter 7* develops the related microservices and event-driven patterns in more detail.

You explored caching across the client, network, application, and database layers, along with distribution and proxy patterns. You also compared memcached, Redis OSS, and Valkey against application and operational requirements.

You learned how MVC and Domain-Driven Design organize business logic, user interaction, and domain boundaries so that systems can evolve without mixing user experience, rules, and data handling.

Circuit breakers and bulkheads help reduce cascading failures. The floating IP pattern can support some legacy modernization cases, while new cloud-native systems generally use load balancing, health checks, service discovery, and automated failover.

Containers support consistent deployment and efficient resource use. Database patterns covered read replicas, sharding, high availability, backups, recovery, and data classification.

Finally, you learned how Clean Architecture and anti-pattern awareness help you build maintainable systems. These same patterns also apply to generative AI and agentic AI systems, where you need clear boundaries for model access, retrieval, memory, tools, policies, evaluation, observability, and human approval.

As a solutions architect, your goal is not to apply every pattern everywhere. Your goal is to understand the business problem, choose the right pattern, manage trade-offs, and design a system that your organization can build, operate, secure, and improve over time.

In the next chapter, you will explore serverless cloud-native design patterns, including serverless architecture, microservices, queue-based processing, and event-driven solutions.

