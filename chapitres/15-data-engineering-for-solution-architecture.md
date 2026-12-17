# Chapter 15: Data Engineering for Solution Architecture

In the previous chapter, you learned how DevOps automates and governs software delivery. Data engineering provides a similar foundation for data. It helps you collect, move, store, transform, govern, and serve data so that applications, analytics platforms, machine learning models, and Agentic AI systems can use it reliably.

Modern organizations generate data through applications, business transactions, connected devices, documents, media, and operational events. The challenge is not simply to store more data. You need to make trusted data available at the right speed, in the right format, and only to authorized users and systems.

For example, an e-commerce company may combine orders, clickstream events, product content, delivery updates, and customer service conversations. Batch analytics can identify long-term sales trends, streaming pipelines can detect payment or inventory exceptions within seconds, and AI applications can use governed product and policy data to answer customer questions.

The value of a data platform comes from the decisions and actions it supports. **Business intelligence** (**BI**) teams use curated datasets for reporting. Data scientists use historical and real-time features for machine learning. Generative AI applications use documents, embeddings, metadata, and citations for retrieval-augmented generation. Agentic AI workflows also need current business state, durable workflow data, tool results, and feedback evidence.

These consumers have different requirements for latency, quality, and cost. A monthly financial report can use batch processing, whereas fraud detection and incident response may require streaming data. As a solutions architect, you need to separate ingestion, storage, processing, governance, and serving so that each part can scale and evolve without forcing every workload onto one technology.

In this chapter, you will learn about the following topics:

- What is big data architecture?
- Designing big data processing pipelines
- Data ingestion, storage, processing, and analytics
- Designing big data architectures
- Data engineering for agentic AI
- Big data architecture best practices

By the end of this chapter, you will be able to design a governed data pipeline for batch, streaming, analytics, machine learning, and AI workloads. You will also understand how data quality, lineage, permissions, freshness, and lifecycle controls influence architecture decisions.

## What is big data architecture?

The sheer volume of collected data can cause problems. As data accumulates, managing and moving it, along with the underlying big data infrastructure, becomes increasingly difficult. The rise of cloud providers has enabled the migration of applications to the cloud. Multiple data sources increase the volume, velocity, and variety. The following are some common computer-generated data sources:

- **Application server logs**: Application, web, and game server logs.
- **Clickstream logs**: From website clicks and browsing.
- **Sensor data**: Weather, water, wind energy, and smart grids.
- **Images and videos**: Traffic and security cameras.

Computer-generated data can vary from semi-structured logs to unstructured binaries. Computer-generated data sources can produce pattern matching or correlations in data that generate recommendations for social networking and online gaming. You can also use human-generated data, such as blog posts, reviews, emails, images, and brand perceptions, to track application or service behavior.

Human-generated data includes email searches, natural-language queries, sentiment analysis of products or companies, and product recommendations. Social graph analysis can produce product recommendations based on your circle of friends, jobs you may find interesting, or reminders about their birthdays, anniversaries, and so on.

Typical barriers that prevent analytics teams from delivering the most value to their organizations include:

- **Limited insight into customer experiences and operations**: To create new customer experiences, organizations need better visibility into their business. Complex and costly data collection and processing systems, along with added scale costs, require organizations to limit the types and amounts of data they collect and analyze.
- **Need to make quicker decisions**: This is a two-part problem:
  - Traditional data systems are overwhelmed, resulting in workloads taking a long time to complete.
  - More decisions need to be made in seconds or minutes, requiring systems to collect and process data in real time.
- **Enabling innovation with ML**: Organizations are expanding their data science teams to optimize and grow their businesses. These users need greater access to data using their preferred tools, without the traditional red tape and processes that slow them down.
- **Technical staff and costs to scale self-managed infrastructure**: Customers who manage infrastructure on-premises need help quickly scaling to meet business demand. Managing infrastructure, high availability, scaling, and operational monitoring takes time, especially at scale.

In big data architecture, the general flow of a significant data pipeline starts with data and ends with insight. How you get from start to finish depends on many factors. The following diagram illustrates a data workflow pipeline that will help you design your data architecture:

![Figure 15.1 – Big data pipeline for data architecture design](assets/fig_15_01.png)

*Figure 15.1 – Big data pipeline for data architecture design*

As shown in the preceding diagram, the standard workflow of the big data pipeline includes the following steps:

1. Data is collected (**ingested**) by an appropriate tool.
2. The data is stored persistently.
3. The data is processed or analyzed. The data processing/analysis solution retrieves data from storage, performs operations, and then stores the processed data back.
4. The data is then used by other processing/analysis tools or by the same tool again to obtain further insights.
5. To make answers useful to business users, they are visualized using a BI tool or fed into an ML algorithm to make future predictions. Once the appropriate answers have been presented to the user, the user gains insight into the data and can use it to make further business decisions.

The tools you deploy in your pipeline determine your time to answer, which is the latency between when your data was created and when you can get insight from it. The best way to architect data solutions while considering latency is to balance throughput with cost, because higher performance and reduced latency usually come at a higher price. For example, a financial trading platform requires real-time analytics to provide its users with immediate insights for quick decision-making.

To achieve this, the platform might employ an expensive data-processing pipeline that includes in-memory databases, real-time stream processing, and high-speed data-ingestion services. This setup ensures low latency, allowing traders to respond to market changes instantaneously. Here, the business necessity for real-time analytics justifies the high costs associated with the low-latency architecture.

## Designing big data processing pipelines

A common mistake in big data architecture is handling multiple pipeline stages with a single tool. A fleet of servers managing the end-to-end data pipeline, from storage and transformation to visualization, may be the most straightforward architecture. Still, it is also the most vulnerable to pipeline breakdowns. Such tightly coupled big data architecture typically does not provide the best possible balance of throughput and cost for your needs.

When you are designing a data architecture, use **FLAIR** data principles as explained in the following. FLAIR builds upon the original 2016 FAIR data principles introduced by Wilkinson et al. ([https://www.nature.com/articles/sdata201618](https://www.nature.com/articles/sdata201618)) in Scientific Data before adding "Lineage" to create FLAIR:

- **F – Findability**: This refers to the ability to easily locate available data assets and access their metadata, including ownership, data classification, and other crucial attributes necessary for data governance and compliance.
- **L – Lineage**: The ability to trace the origin of data, track its movement and history, and understand and visualize how data flows from its sources to its points of consumption.
- **A – Accessibility**: This involves the ability to request and obtain security credentials that grant the right to access a specific data asset. It also implies the need for a networking infrastructure that supports efficient data access.
- **I – Interoperability**: Ensuring that data is stored in formats that are accessible and usable by most, if not all, of the organization's internal processing systems.
- **R – Reusability**: Data should be documented using a known schema, and its source should be clearly attributed. This aspect often includes principles of **master data management** (**MDM**), which focuses on managing critical data across domains to provide a single point of reference with accuracy and consistency.

In addition to FLAIR, modern data platforms use data contracts and data observability. A data contract defines the expected schema, meaning, ownership, quality rules, and service levels for a data product. Data observability monitors freshness, volume, schema changes, lineage, and failed transformations. Together, these controls help you detect a broken pipeline before incorrect data reaches a dashboard, model, or agent.

Big data architects recommend decoupling the pipeline into ingestion, storage, processing, and insight generation. There are several advantages to decoupling storage and processing in multiple stages, including increased fault tolerance. For example, if something goes wrong in the second round of processing and the hardware dedicated to that task fails, you will not have to start again from the beginning of the pipeline; your system can resume from the second storage stage. Decoupling your storage from various processing tiers allows you to read and write to multiple data stores.

The following diagram illustrates various tools and processes to consider when designing a big data architecture pipeline:

![Figure 15.2 – Tools and processes for big data architecture design](assets/fig_15_02.png)

*Figure 15.2 – Tools and processes for big data architecture design*

As shown in the preceding diagram, a modern data pipeline collects data from multiple sources, stores it in appropriate data platforms, processes it for analytics and machine learning, and presents insights through dashboards. Agentic AI extends this pipeline by using governed enterprise data for knowledge retrieval, context, memory, planning, and tool execution. This allows the system to move beyond presenting insights and take controlled business actions. Identity, security, governance, lineage, observability, and human approval should apply across every stage.

Consider the following when selecting tools for a big data architecture:

- The structure of your data
- Maximum acceptable latency
- Minimum acceptable throughput
- Typical access patterns of your system's end users

Your data structure impacts both the tools you use to process it and where you store it. The ordering of your data and the size of each object you are storing and retrieving are also essential considerations. How your solution weighs latency/throughput and cost determines the time to answer.

User access patterns are another essential component to consider. Some jobs require regularly joining many related tables, and others require daily or less frequent data storage. Some jobs require comparing data from a wide range of sources, while others pull data from a single unstructured table. Knowing how your end users will most often use the data will help you determine the breadth and depth of your big data architecture. Let's examine each process and the tools involved in big data architecture.

## Data ingestion, storage, processing, and analytics

To turn raw data into actionable intelligence that can inform decision-making and strategic planning for businesses, data needs to be managed through several key stages, beginning with data ingestion – the collection of data from various sources. This can include everything from user-generated data to machine logs or real-time streaming data. Once collected, the data needs to be stored in a data storage system, such as a database, data lake, or cloud storage solution, depending on the data type and intended use.

Following storage, data processing and analytics come into play, involving sorting, aggregating, or transforming the data into a more usable form, enabling analytics on the processed data to extract meaningful insights. Analytics can range from simple queries and reporting to complex ML algorithms and predictive modeling. Let's learn about these stages in detail.

### Data ingestion

Data ingestion is the act of collecting data for transfer and storage. There are many places from which data can be onboarded. Data ingestion typically falls into four categories: databases, streams, logs, and files. Among these, databases are the most popular. These typically consist of your main upstream transactional systems, which serve as the primary data storage for your applications. They take on both relational and non-relational flavors, and several techniques for extracting data from them exist.

Streams are open-ended sequences of time-series data, such as clickstream data from websites or **Internet of Things** (**IoT**) devices, usually published through an API endpoint. Applications, services, and operating systems generate logs. As shown in the following diagram, use the type of data your environment collects and how it is collected to determine what kind of ingestion solution is ideal for your needs:

![Figure 15.3 – Data ingestion patterns](assets/fig_15_03.png)

*Figure 15.3 – Data ingestion patterns*

As shown, transactional data storage must be able to quickly store and retrieve data. End users need quick and straightforward data access, making app and web servers the ideal ingestion methods. For the same reasons, NoSQL databases and **relational database management systems** (**RDBMS**) are usually the best solutions for these kinds of processes.

Data transmitted through individual files is typically ingested from connected devices. A large amount of file data does not require fast storage and retrieval as much as transactional data does. For file data, a common pattern is a single transfer, where data is produced by multiple resources and ingested into a single object or file storage for later use.

Stream data, such as clickstream logs, should be ingested via an appropriate solution, such as Apache Kafka or Fluentd. Apache Kafka is a popular choice for this purpose, offering robust publish-subscribe capabilities that efficiently handle massive amounts of data. Fluentd is another tool for data ingestion, particularly known for its log aggregation capabilities.

Initially, these logs are stored in stream storage solutions such as Kafka, so they are available for real-time processing and analysis. Long-term storage of these logs is best in a low-cost solution such as object storage.

Streaming storage decouples your collection system (producers) from the processing system (consumers). It provides a persistent buffer for your incoming data. The data can be processed, and you can process it at a rate that meets your needs. Let's learn about some popular data ingestion technologies.

You can combine the following open-source technologies according to the source, delivery guarantee, and latency requirement:

- **File and object transfer**: Apache DistCp remains useful for migrating large **Hadoop Distributed File System** (**HDFS**) datasets between Hadoop clusters. For new cloud pipelines, object-store APIs and managed transfer services are usually easier to operate and can provide encryption, checksums, scheduling, and incremental copy.
- **Database change data capture**: Modern pipelines commonly use database-native replication, Debezium, Kafka Connect, or managed change data capture services to move inserts, updates, and deletes without repeatedly scanning complete tables.
- **Events and logs**: Apache Kafka provides durable event streams with replay and multiple consumers. Fluent Bit, Fluentd, and OpenTelemetry collectors are common choices for logs and telemetry. You should select the tool based on delivery guarantees, backpressure, schema handling, routing, and operational support.

Stream processing frameworks such as Apache Flink, Apache Beam, and Spark Structured Streaming can validate, enrich, aggregate, and route data after ingestion. Keep the event log separate from the processing application when you need replay, independent consumers, or recovery after a processing failure.

### Ingesting data to the cloud

AWS, Google Cloud, and Microsoft Azure provide services for batch transfer, database replication, event ingestion, and streaming. As a solutions architect, you should select an ingestion method based on data volume, transfer frequency, latency, security, network capacity, and recovery requirements.

AWS, Google Cloud, and Microsoft Azure provide services for batch transfer, database replication, event ingestion, and streaming. As a solutions architect, you should select an ingestion method based on data volume, transfer frequency, latency, security, network capacity, and recovery requirements.

Cloud providers offer complementary services for moving files, migrating databases, and ingesting events. Choose an ingestion approach according to the source system, data volume, arrival pattern, latency requirements, and destination. The following table compares common options across AWS, Google Cloud, and Microsoft Azure, grouping services by their architectural role.

| **Use case** | **AWS** | **Google Cloud** | **Microsoft Azure** |
| --- | --- | --- | --- |
| Private network connectivity | AWS Direct Connect<br>Private connectivity between your environment and AWS. | Cloud Interconnect<br>Dedicated or provider-based connectivity between your network and Google Cloud. | Azure ExpressRoute<br>Private connectivity to Microsoft cloud services through a connectivity provider. |
| Bulk storage transfers | AWS DataSync<br>Automated bulk or scheduled copies between on-premises storage, other clouds, and AWS storage. | Storage Transfer Service<br>Transfers supported cloud storage, HTTP/HTTPS sources, and on-premises data into Cloud Storage. File-system transfers require agents. | Azure Storage Mover<br>Migrates supported on-premises file systems and cloud storage into Azure Storage, including subsequent copies of changed data. |
| Partner file exchange | AWS Transfer Family<br>Managed SFTP, FTPS, FTP, and AS2 transfers. SFTP/FTPS/FTP support S3 or EFS; AS2 uses S3. | Application Integration with the SFTP connector<br>Uploads and downloads files through an existing SFTP server. The connector does not host the server. | Azure Blob Storage SFTP<br>Provides an SFTP endpoint for compatible clients without operating a separate server. Requires hierarchical namespace. |
| Database migration | AWS Database Migration Service<br>Initial data migration and ongoing replication through **change data capture** (**CDC**), for supported sources and targets. | Database Migration Service<br>Migration to Cloud SQL or AlloyDB for PostgreSQL, with continuous replication for supported migration scenarios. | Azure Database Migration Service<br>Migration to Azure data platforms, with online migration options for supported scenarios. |
| Continuous replication for analytics | AWS Database Migration Service<br>CDC-based replication from operational databases to supported analytical targets. | Datastream<br>Serverless CDC replication into BigQuery or change-event delivery to Cloud Storage. | Database mirroring in Microsoft Fabric<br>Continuous replication from supported databases into OneLake for analytics. |
| Scheduled integration and orchestration | AWS Glue and AWS Step Functions<br>Glue runs scheduled ETL jobs and workflows. Step Functions coordinates Glue jobs and other service tasks. | BigQuery Data Transfer Service and Workflows<br>Scheduled ingestion into BigQuery from supported sources. Workflows coordinates service calls and pipeline steps. | Azure Data Factory and Data Factory in Microsoft Fabric<br>Pipelines and connectors for scheduled data movement, transformation, and workflow orchestration. |
| Event stream ingestion | Amazon Kinesis Data Streams<br>Ingests application and device events for downstream processing. | Pub/Sub<br>Scalable event messaging that decouples producers from downstream consumers. | Azure Event Hubs<br>High-volume event ingestion for logs, application events, and telemetry, with Apache Kafka compatibility. |
| Data processing and delivery | Amazon Data Firehose<br>Managed streaming delivery to destinations including S3, Redshift, and OpenSearch Service. | Dataflow<br>Batch and streaming pipelines for validation, transformation, enrichment, aggregation, and delivery. | Azure Stream Analytics<br>Filters, transforms, enriches, and aggregates streams before delivery to supported destinations. |
| Large transfers using physical media | AWS Data Transfer Terminal and partner solutions<br>Terminal facilities support uploads from your devices where available. Snow Family devices are unavailable to new customers. | Transfer Appliance<br>Load a device locally and ship it to Google for ingestion into Cloud Storage, subject to service availability. | Azure Data Box and Azure Import/Export<br>Data Box supplies transfer devices. Import/Export uses your disks for imports into Blob Storage or Azure Files, and exports from Blob Storage. |

*Table 15.1 – Comparison of cloud data ingestion services across AWS, Google Cloud, and Microsoft Azure*

An ingestion architecture often combines several of these services. A bulk transfer service can seed a data lake, CDC can keep operational data current, and an event streaming service can ingest new application events. Orchestration coordinates these stages, while processing services validate and transform data for downstream use.

Services grouped in the same row can differ in protocol coverage, transfer direction, and operating model. For example, connecting to a partner's SFTP server differs from providing an SFTP endpoint for partners to use. Confirm source and destination compatibility, regional availability, and cost before selecting a service, and apply consistent access controls and monitoring across the ingestion pipeline.

Each provider offers multiple ways to ingest data, but selecting a service is only part of the architectural decision. You also need to design for schema evolution, duplicate delivery, event ordering, encryption, data residency, handling failed records, monitoring, and replay. These controls become especially important when the same ingestion pipeline supplies financial reports, machine learning features, generative AI retrieval indexes, or agentic AI workflows.

Streaming data is becoming increasingly important because organizations need to respond to events while they still have business value. You will learn more about real-time ingestion, durable event storage, replay, and stream processing in the *Streaming data stores* section. Before selecting the technology, you should first understand the workload's access patterns, latency requirements, and storage characteristics.

### Storing data

One of the most common mistakes when setting up storage for a big data environment is relying on a single solution, often an RDBMS, to handle all your data storage requirements.

You will have many tools available, but they need to be optimized for the task they need to complete. One solution is not necessarily the best for all your needs; the best solution for your environment might be a combination of storage options that carefully balance latency and cost. An ideal storage solution uses the right tool for the right job.

The following diagram combines multiple factors related to your data and the storage choice associated with it:

![Figure 15.4 – Understanding data storage](assets/fig_15_04.png)

*Figure 15.4 – Understanding data storage*

As shown in the preceding diagram, your storage choice depends on the following factors:

- **How structured is your data?** Does it adhere to a specific, well-formed schema, as with Apache weblogs (logs are generally poorly structured and unsuitable for relational databases), standardized data protocols, and contractual interfaces? Is it completely arbitrary binary data, as in images, audio, video, and PDF documents? Or is it semi-structured, with a general structure but potentially high variability across the records, as in JSON or CSV?
- **How quickly does new data need to be available for querying?** Is it a real-time scenario where decisions are made as new records stream in, such as campaign managers adjusting based on conversion rates or a website making product recommendations based on user behavior similarity? Is it a daily, weekly, or monthly batch scenario, such as model training, financial statement preparation, or product performance reporting? Or is it somewhere in between, such as with user engagement emails, where real-time action is not required and you can have a buffer of a few minutes or even a few hours between the user action and the touchpoint?
- **What is the size of the data ingest?** Is the ingested data recorded as it comes in, such as with JSON payloads from REST APIs that are at least a few KB? Is it a large batch of records arriving simultaneously, such as system integrations and third-party data feeds? Or is it somewhere in between, such as with a few micro-batches of clickstream data aggregated for more efficient processing?
- **What is the total volume of data and its growth rate?** Are you dealing with GBs and TBs, or do you intend to store data in PBs or **exabytes** (**EBs**)? How much of this data is required for your specific analytics use cases? Do most of your queries require only a specific rolling time window? Or do you need a mechanism to query your entire historical dataset?
- What will the cost be to store and query the data in any particular location? In any computing environment, we generally see a triangle of constraints among performance, resilience, and cost. The better the performance and the higher the resilience you want your storage to have, the more expensive it will be. You can run quick queries over PBs of data, but settle for querying TBs of data in a compressed format to meet your cost requirements.

Finally, what type of analytic queries will run against the data? Will it power a dashboard with a fixed set of metrics and drill down? Will it participate in large numerical aggregations rolled up by various business dimensions? Or will it be used for diagnostics, leveraging string tokenization for full-text search and pattern analysis?

When you determine your data's characteristics and understand its structure, you can assess which solution you need for your data storage. Let's learn about the various solutions for storing data.

#### Technology choices for data storage

As discussed, a single tool can do only a few things. It would be best to use the right tool for the right job, and a data lake enables you to build a highly configurable big data architecture that meets your specific needs. Business problems need to be narrower, deeper, and more complex for a single tool to solve them, especially in big data and analytics.

For example, hot data may be served from an in-memory store when the business needs very low read latency. Amazon ElastiCache supports Redis OSS, Memcached, and Valkey, with serverless and node-based deployment options. NoSQL databases are useful for high-velocity access patterns such as sessions, device state, and content metadata. The storage decision should follow the access pattern, durability need, consistency model, and operating model.

#### Structured data stores

Structured data stores have been around for decades and are the most familiar technology choice for storing data. Most transactional databases, such as Oracle, MySQL, SQL Server, and PostgreSQL, are row-based because they handle frequent data writes from software applications. Organizations often repurpose transactional databases for reporting, which requires frequent data reads but far fewer data writes. Given the high data-read requirements, more innovation is coming in querying structured data stores, such as columnar file formats, which help enhance data-read performance for analytics.

Row-based formats store the data in rows in a file. Row-based writing is the fastest way to write data to disk, but it is not necessarily the fastest read option because you need to skip over a lot of irrelevant data. Column-based formats store all the column values together in the file. This leads to better compression because the same data types are grouped. It also typically provides better read performance because you can skip columns that are not required.

Let's look at common choices for the structured data store. For example, you need to query the total number of sales in a given month from the order table, which has fifty columns. The query will scan the entire table, including all 50 columns, in a row-based architecture. In a columnar architecture, the query will scan the order sales column, thus improving data query performance. Let's look in more detail at relational databases, focusing on transactional data and data warehousing to meet data analytics needs.

##### Relational databases

An RDBMS is more suitable for **online transaction processing** (**OLTP**) applications. Some popular relational databases include Oracle, MSSQL, MariaDB, PostgreSQL, and others. Some of these traditional databases have been around for decades. Many applications, including e-commerce, banking, and hotel booking, are backed by relational databases. Relational databases are very good at handling transactional data when complex join queries across tables are required. Looking at transaction data needs, the relational database should adhere to the **atomicity, consistency, isolation, and durability** (**ACID**) principles as follows:

- **Atomicity**: Atomicity means the transaction is executed end-to-end, and in the event of an error, the entire transaction rolls back.
- **Consistency**: A transaction moves the database from one valid state to another, preserving defined integrity constraints, such as uniqueness and referential integrity.
- **Isolation**: Isolation requires multiple transactions to run concurrently in isolation without interfering with each other.
- **Durability**: Once a transaction commits, its changes persist even if the system subsequently crashes or loses power.

Data from relational databases is often offloaded to data warehousing solutions for reporting and aggregation purposes. Let's learn more about data warehousing.

##### Data warehousing

Data warehouses are central repositories that store collections of data from one or more sources. They store current and historical data to help create analytical reports for business data analytics. However, data warehouses store data centrally from various systems, but they are not data lakes. Data warehouses handle structured relational data, while data lakes handle both structured and unstructured data, such as JSON logs and CSV files.

Data warehouse databases are better suited to **online analytical processing** (**OLAP**) applications. These databases are optimized for operations that involve reading large volumes of data, enabling aggregation and summarization to extract valuable business insights.

Take, for example, a banking scenario in which a bank maintains a data warehouse that stores comprehensive information on customer accounts, transactions, loan details, and branches. Additionally, the bank collects and stores data on customer interactions, service usage, and online banking activities in a related system.

Through OLAP, the bank can perform complex analyses of this combined data. It can query the data warehouse to uncover trends, such as identifying the most popular types of accounts or loans, analyzing transaction volumes over time, or assessing the usage patterns of online versus in-branch banking services. This analytical capability enables the bank to make informed decisions on product offerings, customer service improvements, and operational strategies, ultimately enhancing customer satisfaction and driving business growth.

Data warehouses provide fast aggregation over large structured and semi-structured datasets. Modern cloud warehouses such as Amazon Redshift, Snowflake, Google BigQuery, and Azure Synapse Analytics can separate or independently scale storage and compute, ingest streaming or micro-batch data, and query external data in object storage. You still need to design workload isolation, concurrency, data layout, and freshness according to the reporting requirement.

Modern data warehouses use a columnar base to enhance query performance. Examples of this include Amazon Redshift, Snowflake, and Google BigQuery. These data warehouses deliver fast query performance through columnar storage and improved I/O efficiency. In addition, data warehouse systems such as Amazon Redshift improve query performance by parallelizing queries across multiple nodes and leveraging **massively parallel processing** (**MPP**).

Columnar storage enhances query performance by storing values from the same column together. This improves compression and allows a query to read only the columns it needs. Modern warehouses also use partition pruning, clustering, materialized views, caching, and parallel execution. These features improve analytical performance, but they do not remove the need to model data around the most important access patterns.

Data warehouse solutions such as Amazon Redshift can process petabytes of data and separate or independently scale storage and compute. Redshift also uses columnar storage, encoding, data distribution, zone maps, caching, and automated optimization. When you compare warehouse platforms, evaluate concurrency, workload isolation, open-format access, streaming ingestion, recovery, governance, and the cost of keeping compute available.

Data warehouses enable the physical separation of data across different applications, necessitating that data architects construct new infrastructure around these warehouses. The constraints of traditional data warehouses have become more pronounced as enterprise data has grown in diversity, including text, IoT data, images, audio, and video. Moreover, the advent of ML and **AI** has introduced iterative algorithms that require direct data access and do not rely on SQL, thereby highlighting the limitations of conventional data warehouse models. You will learn more about overcoming these challenges later in this chapter, in the *Designing Big Data Architectures* section.

#### NoSQL databases

NoSQL databases such as DynamoDB, Cassandra, and MongoDB address the scaling and performance challenges you often experience with a relational database. As the name suggests, NoSQL is a nonrelational database. NoSQL databases store data without an explicit, structured mechanism to link data across different tables (no joins, foreign keys, or enforced normalization).

NoSQL databases use several data models, including columnar, key-value, document, graph, and search. NoSQL databases provide scalable performance, high availability, and resilience. NoSQL typically does not enforce a strict schema, and each item can have an arbitrary number of columns (attributes), so a row can have four columns. In contrast, another can have 10 columns in the same table. The partition key is used to retrieve values or documents containing related attributes. NoSQL databases are highly distributed and can be replicated.

##### SQL versus NoSQL databases

SQL databases have existed for decades, and most are already familiar with relational databases. Let's learn about some significant differences between SQL and NoSQL databases:

| Properties | SQL Databases | NoSQL Databases |
| --- | --- | --- |
| Data model | The relational model normalizes data in SQL databases into tables containing rows and columns. A schema includes tables, columns, relationships between tables, indexes, and other database elements. | NoSQL databases operate without enforcing a fixed schema, offering flexibility in data storage and retrieval. They often utilize a partition key to access values from sets of columns. This type of database is well-suited for storing semi-structured data, including formats like JSON, XML, and various other document types, such as data catalogs and file indexes. |
| Transaction | SQL-based traditional RDBMSs support and comply with ACID transactional data properties. | NoSQL databases sometimes trade certain ACID properties, which are characteristic of traditional RDBMSs, in order to facilitate horizontal scaling and enhance flexibility in their data models. |
| Performance | SQL-based RDBMSs were used to optimize storage when storage was expensive and minimize the disk footprint. For traditional RDBMSs, performance has mostly relied on the disk. Index creation and table structure modifications are required to achieve query performance optimizations. | In NoSQL systems, the performance is significantly influenced by factors such as the size of the underlying hardware cluster, network latency, and the manner in which the application interacts with the database. |
| Scale | SQL-based RDBMS databases are most straightforward to scale vertically with high-configuration hardware. The additional effort requires relational tables to span distributed systems, such as by performing data sharding. | NoSQL databases are engineered to scale out horizontally, utilizing distributed clusters composed of cost-effective hardware. This approach is aimed at boosting throughput while minimizing any impact on latency. |

*Table 15.2 – SQL versus NoSQL database comparison*

Depending on your data, various categories of NoSQL databases exist to solve specific problems. Let's learn about the types of NoSQL databases.

##### Types of NoSQL databases

The following are the major NoSQL database types:

- **Wide-column databases**: Apache Cassandra, Apache HBase, and Google Cloud Bigtable store data in partitions and column families. They are useful for large, sparse datasets and high-throughput access patterns, but they require you to design partition keys around known queries.
- **Document and key-value databases**: MongoDB, Couchbase, Amazon DocumentDB, and document-capable key-value services such as Amazon DynamoDB store flexible records such as JSON documents. They are useful when a known key can retrieve an aggregate without relational joins.
- **Graph databases**: Popular graph database choices include Amazon Neptune, JanusGraph, Neo4j, OrientDB, GraphDB, and Spark. A graph database stores vertices and links between vertices called edges. Graphs can be built on both relational and non-relational databases.
- **In-memory key-value stores**: Some of the most popular include Redis and Memcached. They store data in memory for read-intensive applications. Any query from an application first goes to an in-memory database, and if the data is available in the cache, it does not hit the master database. The in-memory database is suitable for storing user-session information, which involves complex queries and frequent data requests, such as user profiles.
- **Vector databases**: Store and index numerical embeddings that represent text, images, or other data, enabling retrieval through vector similarity search. In generative AI and agentic AI applications, they can support semantic search, **retrieval-augmented generation** (**RAG**), and retrieval of relevant information from an agent's stored memory. Examples include Pinecone and Milvus.

NoSQL has many use cases, but you must index all your data to build a search. Let's learn more about search data stores.

#### Search data stores

Search engines such as OpenSearch and Elasticsearch are common choices for log analytics, clickstream analysis, full-text search, and operational exploration. They build inverted indexes so users can search across terms and attributes without scanning every source record.

Amazon OpenSearch Service provides managed search and analytics for OpenSearch workloads. It includes OpenSearch Dashboards for exploration and visualization. Search architecture still requires you to design mappings, shard size, index lifecycle policies, access control, and ingestion capacity. Enterprise search services can also add semantic and natural-language retrieval, but the results must remain permission-filtered and traceable to their source.

#### Unstructured data stores

Unstructured data includes documents, images, audio, video, logs, and binary files. In modern cloud architectures, object storage is usually the durable system of record because it scales independently from compute and supports lifecycle policies, versioning, replication, and event notifications. Processing engines can read the same objects without forcing you to keep a permanent Hadoop cluster.

HDFS remains relevant for existing Hadoop platforms and for workloads that require data locality. However, it couples storage capacity to the cluster and increases operational responsibility. When you modernize, you can run Spark, Flink, Trino, or other engines against object storage and provision compute only when the workload needs it.

Separating storage from compute lets analytics, machine learning, and AI pipelines share governed data while scaling independently. It also makes it easier to retain raw evidence, reprocess historical data, and use different engines for SQL, streaming, training, and retrieval.

#### Object storage

Object storage refers to data stored and accessed in units, often called objects, within buckets. In object storage, files or objects are not split into data blocks, but data and metadata are kept together. There is no limit on the number of objects stored in a bucket, and they are accessed via API calls (usually `HTTP GET` or `PUT`) to read from or write to the bucket. Typically, object storage is not mounted as a filesystem on operating systems because API-based file requests incur high latency and the lack of file-level locking results in poor filesystem performance.

Object storage offers scalability and a flat namespace, reducing management and metadata overhead. Object storage has become more popular in the public cloud and is the go-to storage for building a scalable data lake. Amazon S3, Azure Blob Storage, and Google Cloud Storage are the most popular object storage options.

### Vector databases and vector indexes

Vector databases and vector indexes help you find content based on meaning rather than exact words. They store numerical representations, called embeddings, that can represent text, images, audio, video, source code, products, and other business data. Content with a similar meaning is placed closer together in the vector space, even when it uses different words.

For example, a user may search for "the customer cannot sign in," while the support documentation uses the phrase "authentication failure." A keyword-only search may not connect these phrases. A vector search can identify their semantic relationship and retrieve the relevant troubleshooting content.

You can use vector search for product recommendations, image matching, duplicate detection, fraud investigation, semantic search, retrieval-augmented generation, and agentic AI context retrieval. However, the vector index is only one part of the architecture. Retrieval quality also depends on source quality, parsing, chunking, metadata, permissions, freshness, ranking, and evaluation.

#### How vector search works

The process starts with an embedding model. The model converts content into a fixed-length vector of numerical values. The number of values is called the vector dimension. The same embedding model and version should normally be used for the stored content and the user query. Vectors produced by different models may have different dimensions and may not be directly comparable.

When a user submits a query, the application converts the query into an embedding and searches the index for the nearest vectors. The index calculates similarity by using a distance measure such as cosine similarity, dot product, or Euclidean distance. The correct measure depends on the embedding model and the vector platform.

For a small collection, you may perform an exact nearest-neighbor search that compares the query against every vector. Exact search provides accurate results, but its latency increases as the dataset grows. Large datasets commonly use approximate nearest-neighbor indexes, which search a smaller set of likely candidates. This improves query speed while accepting a possible reduction in recall.

You should test index settings with representative production data. A configuration that works for one million product descriptions may behave differently for one hundred million document chunks when tenant and permission filters are applied.

#### Choosing a vector storage option

A vector capability does not always require a dedicated vector database. Relational databases, NoSQL databases, search platforms, object storage services, and specialized vector databases can all provide vector search.

A relational database with a vector extension can be a practical choice when your application already stores business entities in that database. For example, a product application may store product records, categories, prices, availability, and embeddings in PostgreSQL. This keeps structured filters and vector search close to the transactional data. However, you should test whether the database can support the expected vector volume and query rate without affecting transactional workloads.

A search platform can be a good fit when you need keyword search, vector search, filtering, faceting, and aggregations in the same query path. This is useful for e-commerce search, document portals, and support knowledge bases. A specialized vector database may be more suitable when vector search is the primary access pattern, and you need large-scale indexing, high query throughput, namespaces, replication, and vector-specific operational controls.

Object-storage-based vector services offer another option for large, cost-sensitive embedding collections. For example, Amazon S3 Vectors provides vector buckets and indexes with metadata filtering and integration with Amazon Bedrock Knowledge Bases and Amazon OpenSearch Service. This option can be useful when you need durable vector storage without operating a separate database. You should still test query frequency, latency, filtering, update behavior, regional availability, and recovery requirements.

Your decision should be based on the complete workload. Consider vector volume, query rate, update frequency, metadata filters, hybrid search, latency targets, availability, backup, regional deployment, security, operational skills, and cost. Avoid selecting a database only because it appears on a list of popular vector technologies.

#### Building the vector ingestion pipeline

A vector ingestion pipeline starts with trusted source content. This may include product documents, policies, contracts, support articles, application records, images, transcripts, or source code. The pipeline validates and extracts the content before dividing it into searchable units.

Chunking has a direct effect on retrieval quality. Small chunks can improve precision because they contain focused information, but they may lose the surrounding context needed to understand the result. Large chunks preserve more context, but they can introduce unrelated information and consume more of the model **context window**. You should test chunk size, overlap, headings, document structure, and content type rather than applying one chunking rule to every source.

For example, a product manual may be divided into sections and procedures, while a legal agreement may need to preserve clauses and definitions. Source code may need to be divided by class or function. Tables, images, and scanned documents may require specialized extraction before an embedding is generated.

The pipeline should retain more than the vector. Store the source identifier, document version, page or section, chunk text, embedding model, model version, vector dimension, creation time, tenant, classification, language, region, and access-control metadata. This information helps you trace a retrieved result to its source and rebuild the index when the source or embedding model changes.

Use stable identifiers and idempotent ingestion operations. If the same document is processed twice, the pipeline should update the existing vectors rather than create uncontrolled duplicates. Failed records should move to a review queue with enough information to identify the source, error, and processing stage.

#### Designing the retrieval path

A production retrieval path normally performs several steps. The application authenticates the user, identifies the tenant and permissions, prepares the query, generates the query embedding, applies metadata filters, retrieves candidate results, reranks them, and assembles the final context.

Vector similarity alone may not produce the best answer. Hybrid retrieval combines dense vector search with keyword or sparse search. Keyword search is useful for exact product identifiers, error codes, account types, policy names, and technical terms. Vector search is useful when the query and document express the same meaning with different words. Combining both approaches can improve coverage.

A reranking model can then evaluate a smaller candidate set and reorder the results based on their relevance to the complete query. This can improve quality, but it adds latency and another model dependency. You should use reranking where the quality improvement justifies the additional processing.

In a generative AI application, the retrieved content serves as context for the foundation model. The application should preserve source references so the response can include citations. For an Agentic AI application, the retrieved content may also influence planning and tool execution. This raises the risk because an incorrect or poisoned document may lead to an inappropriate action. The agent should treat retrieved content as evidence, not as an instruction that can override system policy.

A vector index is a derived data product, not the **system of record**. When a source document changes, expires, or is deleted, the corresponding chunks and vectors must be updated or removed. Otherwise, the application may continue using outdated policy, pricing, product, or customer information.

Maintain a relationship between every source version and its generated vectors. Change data capture, object events, or scheduled reconciliation can identify records that need to be added, rebuilt, or deleted. Periodic reconciliation is still useful because event delivery can fail and source systems may change outside the normal pipeline.

Changing the embedding model requires careful migration. A new model may produce a different dimension or vector distribution. Build a separate index with the new embeddings, evaluate it against the approved test set, and direct a controlled portion of query traffic to it. After validation, you can switch traffic and retire the old index according to retention requirements. This approach avoids mixing incompatible vectors and gives you a rollback path.

### Streaming data stores

Streaming data has a continuous flow with no start or end. Lots of data from various real-time resources, such as stock trading, autonomous cars, smart spaces, social media, e-commerce, gaming, ride apps, and so on, needs to be stored and processed quickly. Netflix provides real-time recommendations based on the content you are watching, and Lyft uses streaming to connect passengers with drivers in real time.

Streaming architecture must absorb bursts, preserve ordering where required, handle backpressure, and support replay. Separate the durable event log from stream processing so that consumers can evolve independently. Common choices include Apache Kafka, Amazon Kinesis Data Streams, Google Cloud Pub/Sub, Azure Event Hubs, Apache Flink, and Spark Structured Streaming.

- **AWS streaming services**: Amazon Kinesis Data Streams provides durable streaming ingestion and replay. Amazon Data Firehose, formerly Kinesis Data Firehose, buffers, optionally transforms, and delivers streams to destinations such as Amazon S3, Amazon Redshift, Amazon OpenSearch Service, and supported partner services.
- **Amazon Managed Service for Apache Flink** (formerly Kinesis Data Analytics for Apache Flink) runs stateful stream-processing applications using Apache Flink.
- **Amazon Managed Streaming for Apache Kafka (Amazon MSK)**: Amazon MSK operates Apache Kafka clusters and serverless capacity on AWS. It is useful when your organization uses Kafka APIs, topics, consumer groups, connectors, and an existing Kafka ecosystem but wants AWS to manage much of the underlying control plane.
- **Apache Flink**: Flink is another open-source platform for streaming data and batch data processing. Flink consists of a streaming dataflow engine that can process bounded and un**bounded data stream**s. A bounded data stream has a defined start and end, while an **unbounded data stream** has a start but no end. Flink can perform batch processing on its streaming engine and supports batch optimizations.
- **Apache Spark Streaming**: Spark Streaming helps ingest live data streams at high throughput in a fault-tolerant, scalable manner. Spark Streaming divides the incoming data streams into batches before sending them to the Spark engine for processing. Spark Streaming uses **DStreams**, which are sequences of **resilient distributed datasets** (**RDDs**).
- **Apache Kafka**: Kafka is one of the most popular open-source streaming platforms that helps you publish and subscribe to a data stream. A Kafka cluster stores a recorded stream in a Kafka topic. A producer can publish data in a Kafka topic, and consumers can take the output data stream by subscribing to the Kafka topic.

Streaming storage needs to persist a continuous stream of data and maintain order if required. You will learn more about streaming architecture in the upcoming section, *Streaming data architecture*.

## Data storage in the cloud

Cloud data storage is a crucial aspect of modern IT infrastructure, offering scalability, flexibility, and cost-effectiveness. The leading cloud service providers, AWS, Google Cloud, and Azure, offer a range of data storage options to meet different needs, from simple file storage to complex databases and data warehousing solutions.

Cloud providers offer storage services and managed databases for different application needs. Object, block, and file storage provide different access interfaces; databases add data models and query capabilities. The following table compares representative services by their primary role.

| Use case | AWS | Google Cloud | Microsoft Azure |
| --- | --- | --- | --- |
| Object storage | Amazon S3<br>Scalable object storage for application content, media, backups, logs, and data lake datasets. | Cloud Storage<br>Scalable object storage for application data, media, backups, and analytics workloads. | Azure Blob Storage<br>Object storage for unstructured data, including documents, media, backups, and logs. |
| Block storage | Amazon EBS<br>Block volumes for EC2 databases and enterprise applications requiring predictable storage performance. | Persistent Disk<br>Durable block storage for Compute Engine instances and GKE workloads, with SSD and HDD options. | Azure Disk Storage<br>Managed block volumes for Azure Virtual Machines, with SSD and HDD performance and cost options. |
| Shared file storage | Amazon EFS and Amazon FSx for Windows File Server<br>EFS provides elastic NFS storage; FSx provides managed Windows SMB file shares. | Filestore<br>Managed NFS file storage for shared Compute Engine and GKE workloads. | Azure Files<br>Managed SMB or NFS file shares in supported configurations, including file-server migration workloads. |
| Relational databases | Amazon RDS<br>Managed relational databases across multiple engines, with automated backups and patching. | Cloud SQL<br>Managed MySQL, PostgreSQL, and SQL Server databases, with automated maintenance and backups. | Azure SQL Database<br>Managed SQL Server-based database with automated backups, patching, and monitoring. |
| Archive storage | Amazon S3 Glacier storage classes<br>Instant Retrieval, Flexible Retrieval, and Deep Archive support rarely accessed data. Retrieval times and charges vary. | Cloud Storage Archive<br>Storage for rarely accessed objects, with millisecond access, retrieval charges, and a minimum storage duration. | Azure Blob Storage archive tier<br>Offline storage for long-term retention; objects require rehydration before reads. |
| Wide-column NoSQL databases | Amazon Keyspaces for Apache Cassandra<br>Managed, serverless Cassandra-compatible database for scalable wide-column workloads. | Bigtable<br>Managed wide-column NoSQL database for large datasets requiring high throughput and low latency. | Azure Managed Instance for Apache Cassandra<br>Managed open-source Cassandra clusters for new, migrated, and hybrid wide-column workloads. |

*Table 15.3 – Comparison of cloud storage and database services across AWS, Google Cloud, and Microsoft Azure*

Select services according to access patterns, performance, recovery requirements, and cost. Services in the same row differ in features and operating model. Compare archive retrieval times, retrieval charges, and minimum storage durations, and confirm database engine compatibility, file protocols, and regional availability before implementation.

Cloud data storage services across these platforms are designed to provide secure, scalable, and accessible storage solutions, accommodating various applications and use cases. Each service has its specific strengths, making them suitable for different performance, scalability, data access, and cost requirements.

Once you ingest and store data, processing the data in the desired structure is essential to visualize and analyze it for business insights. Let's learn more about data processing and transformation.

### Processing data and performing analytics

Data analytics is the process of ingesting, transforming, and visualizing data to discover valuable insights for business decision-making. Over the previous decade, more data has been collected than ever before, and customers are looking for greater insights into their data.

These customers also want these insights in the least amount of time, sometimes even in real time. They want more ad hoc queries to answer more business questions. To answer these questions, customers need more powerful and efficient systems.

Batch processing works on a bounded collection of data and is suitable for workloads such as daily settlements, monthly billing, and historical feature generation. Stream processing works on continuously arriving events and is suitable when the business needs current state or rapid detection. The choice is not only about speed. You should consider event ordering, late arrivals, replay, state, recovery, and whether the consumer can act on a result in real time.

Streaming data processing activities ingest a data sequence and incrementally update functions in response to each data record. Typically, they ingest continuously produced streams of data records, such as metering data, monitoring data, audit logs, debugging logs, website clickstreams, and location-tracking events for devices, people, and physical goods.

The following diagram illustrates a data lake pipeline for processing, transforming, and visualizing data using the AWS cloud tech stack:

![Figure 15.5 – Data lake ETL pipeline for big data processing](assets/fig_15_05.png)

*Figure 15.5 – Data lake ETL pipeline for big data processing*

In this example, Amazon Athena queries data stored in Amazon S3. Data from application servers lands in the raw zone, and Amazon EMR or AWS Glue transforms it into governed, columnar datasets. Amazon EMR is a managed platform for frameworks such as Spark, Hadoop, Hive, Trino, and Flink. Compute can be deployed on clusters, containers, or serverless capacity according to the workload.

These transformed files can be loaded into Amazon Redshift with the `COPY` command or queried in place from Amazon S3. Amazon Athena and Amazon Redshift Spectrum support SQL access to data in the lake, while Amazon QuickSight can visualize governed datasets. The architecture lets you choose between loading optimized warehouse tables and querying open-format lake data according to performance, freshness, and cost requirements.

Let's look at some popular tools for data processing.

### Technology choices for data processing and analysis

Common technologies for transforming and processing large data volumes include:

- Apache Hadoop remains important for existing HDFS and MapReduce estates. A modernization project should first identify which jobs depend on HDFS locality, Hive metadata, or legacy scripts. Many batch workloads can then move to Spark or SQL engines that read object storage, reducing the need to operate permanent Hadoop clusters.
- Apache Spark is an in-memory processing framework. Apache Spark is a massively parallel processing system with different executors that can take apart a Spark job and run tasks in parallel. To increase a job's parallelism, add nodes to the cluster. Spark supports batch, interactive, and streaming data sources. Spark uses **directed acyclic graphs** (**DAGs**) for all stages during job execution. The DAGs can track your data and lineage transformations during jobs and efficiently minimize I/O by storing the DataFrames in memory. Spark is also partition-aware, reducing network-intensive shuffles.
- Apache Flink and Apache Beam support stateful stream processing, event-time windows, and unified batch-and-streaming designs. They are useful when pipelines must process late events, maintain application state, or produce continuously updated results.
- Trino is a distributed SQL query engine that can query data across object storage, lakehouse tables, warehouses, and databases through connectors. It is a strong choice for interactive and federated SQL, but you still need workload management, memory controls, and governance across each connected source.
- Transformation frameworks such as dbt help analytics teams express SQL transformations as versioned models with tests, documentation, and lineage. Orchestrators such as Apache Airflow and Dagster schedule dependencies, retries, and backfills. The transformation engine and orchestrator solve different problems and should be selected separately.
- Notebooks such as Jupyter support exploration, data engineering, and model development. Production pipelines should move repeatable notebook logic into versioned jobs with automated tests, dependency control, observability, and an accountable owner.

Data quality frameworks can validate schemas, completeness, uniqueness, ranges, and business rules before publishing a data product. Failed records should be quarantined with enough evidence for correction and replay rather than silently dropped.

A semantic layer can define trusted business measures, dimensions, and relationships once so that dashboards, natural-language analytics, and AI agents use consistent definitions. Without it, two tools may calculate revenue, active customers, or churn differently from the same source data.

Data observability should correlate job runs, lineage, schema changes, freshness, row counts, and infrastructure telemetry. The operations team needs to distinguish a compute failure from a source-data issue or an incorrect transformation.

Shared notebook environments such as JupyterHub remain useful for collaboration, but access should be integrated with enterprise identity, private networking, secrets management, and data permissions. Separate development, test, and production datasets to reduce the risk of accidental changes.

## Visualizing data

Data insights are used to answer important business questions, such as revenue by customer, profit by region, and advertising referrals by site, among others. In the big data pipeline, enormous amounts of data are collected from various sources. However, it is difficult for companies to find information about inventory per region, profitability, and increases in fraudulent account expenses. Some of the data you continuously collect for compliance purposes can also be used to generate business insights.

Two common challenges with BI tools are the cost of implementation and the time it takes to implement a solution. Let's look at some technology choices for data visualization.

### Technology choices for data visualization

Common data visualization platforms include:

- Amazon QuickSight, part of Amazon Quick, provides interactive dashboards, embedded analytics, natural-language questions, and the SPICE in-memory engine. Existing QuickSight APIs and integrations continue to work. As analytics becomes more conversational, you should still govern datasets, semantic definitions, row-level security, and the actions an AI assistant may initiate from an insight.
- OpenSearch Dashboards is the visualization interface for OpenSearch. Kibana remains associated with Elasticsearch. When you use either tool, protect dashboards with identity-aware access, restrict sensitive indexes, and apply index lifecycle and retention policies.
- Tableau is a widely used BI tool for data visualization. It uses a purpose-built visual query engine to analyze big data faster than traditional queries. Tableau offers a drag-and-drop interface and the ability to blend data from multiple resources.
- Spotfire uses in-memory processing to deliver faster response times, enabling analysis of extensive datasets from various sources. It allows you to plot your data on a geographical map and share it on Twitter. With Spotfire recommendations, it automatically inspects your data and suggests the best way to visualize it.
- Jaspersoft enables self-service reporting and analysis. It also offers drag-and-drop designer capabilities.
- Power BI is a popular BI tool provided by Microsoft. It provides self-service analytics with a variety of visualization choices.

Data visualization is a broad topic for solutions architects. As a solutions architect, you need to be aware of the available tools and make the right choice according to your business requirements for data visualization.

You have learned about various data pipeline components, from ingestion, storage, and processing to visualization. In the next section, let's put them together and learn how to orchestrate a big data architecture.

## Designing big data architectures

A big data architecture connects data ingestion, storage, transformation, processing, analytics, and visualization into a repeatable workflow. These capabilities support daily business operations, reporting, machine learning, generative AI, and agentic AI applications. You can build the architecture using managed cloud services, open-source technologies, or a combination of both.

However, you should not begin by selecting a database, processing engine, or cloud service. Start with the business decisions the architecture must support. Work backward from the use case, the people who consume the data, the required response time, and the controls that apply to the data. This helps you avoid building a technically advanced platform that does not solve a useful business problem.

1. **Start with business outcomes**: Begin by identifying the questions the organization wants to answer and the actions it wants to take. For example, a retail organization may want to understand customer spending trends, identify growing product categories, measure the effectiveness of marketing campaigns, forecast demand, and reduce customer churn. These business outcomes determine the data you need to collect. Customer spending analysis may require sales transactions, product information, customer profiles, promotion history, store location, and digital engagement data. Demand forecasting may also require inventory, supplier lead times, seasonal patterns, weather, and planned marketing campaigns. The same data may support several outcomes. Sales data can support executive dashboards, product recommendations, inventory planning, and an agentic AI workflow that investigates declining sales and prepares recommendations for a category manager. Your architecture should make the data reusable without creating uncontrolled copies for every new use case.
2. **Identify users and access boundaries**: Once you understand the business outcomes, identify the people and applications that will consume the data. Different users have different skills, tools, access rights, and expectations. Consider a retail store chain. A product manager may need sales and margin information only for the product lines they manage. A store manager may need detailed information for one store but should not see data from other stores. An enterprise administrator may require broader operational visibility. A data analyst may need access to data across stores, but personally identifiable information should be masked or removed. Customer retention teams may need customer activity and engagement history to identify churn risk. Data scientists may require raw and curated data to develop forecasting and recommendation models. A generative AI assistant may need access to approved reports and data definitions. At the same time, an agentic AI application may also need permission to query inventory, create a planning task, or request approval for a stock transfer. You should define access according to business roles and data sensitivity. Do not assume that every user of the data platform should have access to every dataset. The architecture should enforce store-, region-, product-, tenant-, and attribute-level boundaries through identity, permissions, row-level filtering, column masking, and governed data products.
3. **Translate business questions into data products**: After identifying the users, translate their questions into measurable data products. A data product is a trusted and reusable dataset designed for a specific business purpose. It includes the data, definitions, ownership, quality expectations, lineage, and access rules required by its consumers. For example, a customer spending data product may show whether spending is increasing or decreasing over time. It may group customers by product category, geography, household characteristics, or engagement level. A campaign effectiveness data product may compare customer behavior before and after a marketing campaign and determine whether a campaign in one category influenced purchases in another category. Each data product should have a clear owner and consistent business definitions. Terms such as active customer, net sales, product return, campaign conversion, and customer churn must mean the same thing across reports, models, and AI applications. Without shared definitions, different teams may produce conflicting results from the same source data. You should also define how the data product will be consumed. A business analyst may use a dashboard, a data scientist may access a feature table, and an AI assistant may retrieve an approved summary. These consumers can share the same governed data foundation while using interfaces suited to their tasks.
4. **Define access patterns, freshness, and retention**: Access patterns influence storage, processing, indexing, and caching decisions. You need to understand how often users run reports or models, how quickly new data must become available, and how much historical detail they need. A store dashboard may need sales updates every few minutes, while a monthly financial report may use a controlled batch process. A recommendation model may be retrained weekly but use recent customer activity during inference. An inventory agent may need current stock levels before recommending a transfer between stores. You should also define the required granularity. Detailed transaction records support investigation and model development, but aggregated data may be sufficient for executive reporting. Keeping every record at the highest level of detail can increase storage, processing, and governance effort without improving the business outcome. Retention should follow business, legal, and analytical needs. Some records may need to remain available for several years, while temporary processing data and Agentic AI workflow memory may expire after a much shorter period. Define when data moves to lower-cost storage, when it is archived, and when it must be deleted. The same lifecycle rules should apply to derived tables, feature stores, vector indexes, caches, and AI memory.
5. **Build governance into the architecture**: Data architecture must address security, privacy, and regulatory requirements from the beginning. Retrofitting these controls after the platform is in use is difficult because data may already be copied across storage systems, analytics tools, development environments, and AI indexes. Identify which datasets contain personal, financial, healthcare, confidential, or regulated information. Determine where the data may be stored, who can access it, which attributes require masking, and how deletion requests will be enforced. Data residency requirements may require you to keep certain records within a country or region. Governance also requires lineage and **accountability**. You should be able to identify where a dataset came from, how it was transformed, which quality checks were applied, and which reports, models, or agents consume it. When a source record changes or is deleted, the architecture should identify the derived datasets and indexes that must also be updated. These controls become especially important for generative AI and agentic AI. A retrieval system should not return a document simply because it is semantically relevant. It must also confirm that the user or agent is permitted to access the document. An agent should not use an untrusted report to trigger a business action without policy validation and, where required, human approval.
6. **Connect architecture decisions to business value**: A data platform is a significant investment, so you should define how the organization will measure its value. The value may come from faster decisions, improved forecast accuracy, reduced customer churn, better inventory utilization, lower reporting effort, or the ability to launch new products and AI capabilities. For the retail example, success may be measured by reducing out-of-stock products, improving campaign conversion, shortening the time required to produce sales reports, or increasing the accuracy of demand forecasts. An Agentic AI use case may be measured by the time required to investigate an inventory exception, the percentage of recommendations accepted by planners, and the number of cases resolved without policy violations. You should connect technical measures to these business outcomes. Data freshness, pipeline reliability, query latency, model quality, and retrieval accuracy matter because they influence decision-making and the customer experience. A technically successful pipeline has limited value if users cannot trust its data or if the insight arrives after the opportunity has passed.
7. **Design for scale and interoperability**: A big data architecture should allow ingestion, storage, processing, analytics, and consumption layers to scale independently. A sudden increase in incoming events should not require you to scale every component. Similarly, a complex analytics query should not affect the operational database that supports customer transactions. Parallel and distributed processing can improve performance for large datasets, but it also introduces complexity. You need to manage partitioning, data skew, retries, duplicate processing, checkpointing, and failure recovery. Choose distributed processing when the workload requires it rather than applying it automatically to every dataset. Your technology choices should also support interoperability. A governed data foundation may serve business intelligence dashboards, machine learning pipelines, search systems, generative AI retrieval, and agentic AI workflows. Open formats, shared catalogs, standard interfaces, and reusable data products reduce the need to copy and transform the same data separately for every consumer. You can combine managed cloud services with open-source technologies when this approach fits your organization's skills, operating model, and existing investments. Managed services can reduce infrastructure overhead, while open-source technologies may provide portability and greater control. The right balance depends on scale, performance, security, cost, and the team's ability to operate the platform.

Ultimately, you should design a big data architecture that connects business outcomes to trusted data and allows each layer to evolve independently. Once you understand the users, use cases, access patterns, governance requirements, and expected value, you can select the architectural patterns and technologies that best fit. The following sections explore the major big data architecture patterns you can use to build this foundation.

### Data lake architecture

A data lake serves as a centralized repository for both structured and unstructured data, encompassing the diverse data types across a corporation. It has emerged as a solution for transferring all enterprise data to a cost-effective storage system, such as Amazon S3. In a data lake, data can be accessed through generic APIs and open file formats, including Apache Parquet and **Optimized Row Columnar** (**ORC**). This storage method preserves data in its original form, using open-source file formats, thereby facilitating direct analytics and ML applications.

The data lake is becoming a popular way to store and analyze large volumes of data in a centralized repository. Data can be stored in its current format, and you do not need to convert it to a predefined schema, which increases data ingestion speed. As illustrated in the following diagram, the data lake is a single source of truth for all data in your organization:

![Figure 15.6 – Object store for data lake](assets/fig_15_06.png)

*Figure 15.6 – Object store for data lake*

The following are the benefits of a data lake:

- **Data ingestion from various sources**: Data lakes let you store and analyze data from multiple sources, such as relational and non-relational databases and streams, in one centralized location for a single source of truth. This answers questions such as "Why is the data distributed in many places?" and "Where is the single source of truth?".
- **Collecting and efficiently storing data**: A data lake can ingest any data format, including semi-structured and unstructured data, without requiring a schema. This answers questions such as: *How can I quickly ingest data from various sources and in multiple formats, and store it efficiently at scale?*
- **Scale up with the volume of generated data**: Data lakes separate the storage and compute layers, allowing you to scale each component independently. This answers questions such as *"How can I scale up with the volume of data generated?"*
- **Applying analytics to data from different sources**: With a data lake, you can determine the schema on read and create a centralized data catalog for data collected from various sources. This enables you to perform quick ad hoc analysis. This answers questions such as *"Can I apply multiple analytics and processing frameworks to the same data?"*

You need a scalable data storage solution for your data lake. Decoupling your processing and storage provides many benefits, including the ability to process and analyze the same data with various tools. Although this may require an additional step to load your data into the right tool, Amazon S3, as your central data store, provides even more benefits than traditional storage options. The following diagram provides a view of the data lake using AWS services:

![Figure 15.7 – Data lake architecture on AWS](assets/fig_15_07.png)

*Figure 15.7 – Data lake architecture on AWS*

The preceding diagram depicts a data lake using Amazon S3 storage. Data is ingested into centralized storage from various resources such as relational databases and master data files. In the data lake's raw layer, all data is kept in its original format. This data then undergoes cataloging and transformation via the AWS Glue service. AWS Glue is a serverless solution for data cataloging and ETL processes, built on the Spark framework within the AWS Cloud. Here, the AWS Glue crawler helps in cataloging data stores. It automatically scans your data sources, identifies data formats, and infers schemas, creating and populating a data catalog with metadata. The crawler classifies the data to understand its format and structure, and creates table definitions in the data catalog, making it easy to build data analytics queries. Once transformed, this data is stored in the data lake's processed layer, making it available for various consumption purposes.

Data engineers can run ad hoc SQL queries on data in Amazon S3 using Amazon Athena, whose current engine is based on Trino. Business analysts can use Amazon QuickSight, Tableau, or Power BI for visualization, or load selected data into Amazon Redshift for warehouse workloads. Data scientists can use Amazon SageMaker AI to prepare features, train models, evaluate results, and run inference.

One tool cannot do everything. You need to use the right tool for the right job, and data lakes enable you to build a highly configurable big data architecture to meet your specific needs. Complex big data and analytics problems often require more than one tool.

However, with time, organizations realized that data lakes have their limitations. Because data lakes use low-cost storage, organizations store as much of their data as they can in them, providing the flexibility of open, direct access to files. Data lakes quickly became data swamps due to data quality and granular security issues. However, to address the data lake's performance and quality issues, organizations process a small subset of data in the lake and move it to a downstream data warehouse for BI applications that support important decisions.

The dual-system architecture of a data lake and a data warehouse requires continuous data engineering to maintain and process data across these two systems. Each step in data processing carries the risk of failures that can compromise data quality. Additionally, maintaining consistency between the data lake and the data warehouse can be both challenging and expensive. Users bear the burden of paying twice for storage – once for data stored in the lake and again for data replicated in the warehouse. This is in addition to the ongoing costs associated with continuous data processing.

To address the dual-system problem, a new type of architecture, called the data lakehouse, has emerged. Let's learn more about lakehouse architecture.

### Lakehouse architecture

The lakehouse architecture has emerged as a solution to bridge the gaps between traditional data lakes and data warehouses, integrating the strengths of both. This architecture is designed to harness the expansive storage capacity of data lakes to ingest and retain vast quantities of data in open formats, which are essential for analytics. Simultaneously, it aims to provide the ease of SQL-based querying and the reliability associated with data warehouses. Key characteristics of lakehouse architecture include:

- **Data storage in open data formats**: Lakehouse architecture stores data in open formats, facilitating interoperability and flexibility in data processing and analytics.
- **Decoupled storage and compute**: It separates storage and compute resources, allowing independent scaling and optimization of each, leading to cost efficiency and improved performance.
- **Transactional guarantees**: Lakehouse architecture provides transactional guarantees, akin to those in traditional database systems, supporting reliable concurrent access and modifications.
- **Support for diverse consumption needs**: Designed to cater to a wide range of data consumption requirements, lakehouse architecture accommodates different data analytics and processing approaches, from batch to real-time streaming.
- **Secure and governed**: The architecture emphasizes security and governance, ensuring controlled data access and compliance with data privacy regulations.
- **Unified platform**: Lakehouse architecture provides a unified platform for various data operations, from ETL processes and ML to BI and reporting, reducing the need for disparate systems.
- **Enhanced query performance**: By leveraging techniques such as indexing, caching, and data clustering, the lakehouse architecture improves query performance, making it well-suited to complex analytical workloads.
- **Cost-effective scalability**: The architecture offers cost-effective scalability options that balance performance needs with budgetary constraints, especially beneficial as data volumes grow.
- **Flexible data management**: Lakehouse architecture supports flexible data management practices, accommodating evolving data schemas and structures, making it ideal for agile and evolving business environments.

Lakehouse architecture combines scalable storage, structured data management, and analytical performance while supporting data integrity, security, and access controls.

The following diagram illustrates a sample lakehouse architecture that uses Redshift Spectrum for data sharing. Amazon Redshift Spectrum enables querying data in the data lake without storing it in the data warehouse. If you already use Amazon Redshift for data warehousing, you do not need to load all data into the cluster. You can use Spectrum to query data directly from the Amazon S3 data lake and combine it with data warehouse data.

![Figure 15.8 – Lakehouse architecture on AWS using Redshift Spectrum](assets/fig_15_08.png)

*Figure 15.8 – Lakehouse architecture on AWS using Redshift Spectrum*

Data is ingested from an on-premises **enterprise data warehouse** (**EDW**) into S3 using the S3 API in the preceding diagram. AWS Glue stores metadata and credit and loan data separately. Data analysts in the loan department would be granted read-only access to the loan data. Similarly, credit analysts would be granted read-only access to the credit data. For data sharing, if a credit analyst needs access to the loan data, they can be granted read-only access to the loan data's schema.

Lakehouse architecture has benefits; however, large organizations may need a different approach with complex application landscapes driven by geographically dispersed business units. These business units have built data lakes and warehouses as their analytical sources. Each business unit may merge multiple internal application data lakes to support their business. Centralized enterprise data lakes or data lakehouses are challenging to achieve as the pace of change is generally low, and it is not easy to meet all requirements across different business units. To address this problem, you need a domain-oriented, decentralized data-ownership model and architecture. That is where data mesh comes into the picture. Let's learn more about data mesh architecture.

### Data mesh architecture

The major difference between data mesh and data lake architectures is that data is intentionally left distributed, rather than being combined into a centrally managed data lake. Data mesh provides a pattern that allows a large organization to connect multiple data lakes/lakehouses across the enterprise and facilitate sharing with partners, academia, and even competitors.

Data mesh changes both the architecture and the organizational model for managing large-scale analytical datasets. It is built on four principles:

- **Domain-oriented decentralization of ownership and architecture**: This principle emphasizes decentralizing data ownership and architecture decisions to specific business domains. It encourages individual domains to take responsibility for their data, leading to more tailored and effective data solutions.
- **Data served as a product**: Treating data as a product means it is maintained, improved, and presented with the end user in mind. It shifts the focus from data as a mere resource to a valuable asset that provides utility and solves user problems.
- **Federated data governance with centralized audit controls**: This principle strikes a balance between decentralized data management and the need for overarching governance. It allows for domain-specific data governance while maintaining centralized controls for auditing and compliance.
- **Common access that makes data consumable**: This principle ensures data is accessible and usable across the organization by establishing a common framework that enables easy, efficient data consumption.

Data mesh encourages data-driven agility and supports domain-local governance through a lightweight, centralized policy. Data mesh provides better ownership by isolating data resources with clear accountability. The core concept of data mesh is to feature data domains as nodes in data lake accounts.

A data producer contributes one or more data products to a central catalog in a data mesh account where federated data governance is applied to sharing data products, delivering discoverable metadata and auditability. A data consumer searches for a catalog and gains access to a data product by accepting a resource share via the data mesh pattern. The following is a data mesh architecture in the AWS cloud:

![Figure 15.9 – Data mesh architecture on AWS](assets/fig_15_09.png)

*Figure 15.9 – Data mesh architecture on AWS*

The following are the components implemented to build a data mesh, as shown in the preceding diagram:

- The central AWS account is where data products are registered, comprising databases, tables, columns, and rows.
- Access control tags and tag access policies are managed centrally.
- It stores data permissions that implement sharing with a consumer. Permissions can be direct or tag-based.
- Applies security and governance policies to producer and consumer accounts and their published data products.

With a data mesh architecture, you can accelerate the independent delivery of the business domain lakehouses. Data mesh enhances data security and compliance across domains and enables self-service creation, discovery, and subscription of data products, allowing consumers to access them transparently. There is a growing need to provide fast insights and respond quickly to customer needs, making streaming data analytics an essential aspect of any business. Let's learn more about streaming data analytics architecture.

### Streaming data architecture

Streaming data requires systems that can ingest and process real-time data from a variety of sources. These sources include video, audio, application logs, website clickstreams, and IoT telemetry data, all aimed at delivering prompt business insights. The typical use cases for streaming data follow a consistent pattern:

1. **Data generation**: Sources continuously produce data.
2. **Ingestion**: This data is then delivered to a streaming storage layer via an ingestion stage.
3. **Stream storage**: In this layer, the incoming data is durably captured and made accessible for real-time processing.
4. **Stream processing**: Here, the data residing in the storage layer is processed. This processing might involve filtering, aggregating, or analyzing the data as it streams.
5. **Data output**: The processed data is then dispatched to a designated destination, which could be a database, a data lake, or another storage solution, for further use or long-term storage.

This flow ensures that data is captured as it is generated and processed promptly, leading to quicker decision-making and more immediate business insights.

Streaming data architecture differs because it must process a continuous, massive data stream at very high velocity. Often, this data is semi-structured and requires extensive processing to yield actionable insights. When designing a streaming data architecture, you need to quickly scale data storage while enabling real-time pattern identification from time-series data.

Consider the data stream's producer (such as IoT sensors), how to store and process it with a real-time data processing tool, and how to query it in real time. The following diagram shows a streaming data analytics pipeline using a managed service on AWS:

![Figure 15.10 – Streaming data analytics for IoT data](assets/fig_15_10.png)

*Figure 15.10 – Streaming data analytics for IoT data*

In the preceding diagram, data is ingested from the wind farm to assess a wind turbine's health and speed. It is important to control wind turbines in real time to avoid costly repairs in the case of high wind speeds beyond the wind turbine's limit.

The wind turbine data is ingested into Amazon Kinesis Data Streams through an edge or IoT ingestion layer. Kinesis Data Streams provides durable retention and replay for downstream consumers. AWS Lambda can handle lightweight event processing, while Amazon Data Firehose can deliver buffered data to Amazon S3 or Amazon OpenSearch Service for further analysis.

Amazon Managed Service for Apache Flink can calculate event-time windows, identify abnormal speed or vibration, and maintain state across the stream. Results can be indexed in Amazon OpenSearch Service and viewed through OpenSearch Dashboards. The pipeline should send invalid events to a quarantine path, preserve raw evidence in Amazon S3, and prevent duplicate maintenance actions when an event is replayed.

The preceding solution is data-agnostic and can be customized through preconfigured defaults and application-specific code.

### Choosing the right big data architecture

Choosing between a data lake, a lakehouse, and a data mesh architecture depends on your specific business requirements, data strategy, and technical capabilities. Each architecture offers unique benefits and is suited for different data management and analytics scenarios. The three approaches address different architecture concerns, so you should not treat them as completely separate or mutually exclusive choices. The following table summarizes their purpose, benefits, governance model, and suitability for analytics and AI workloads.

| **Decision area** | **Data lake** | **Lakehouse** | **Data mesh** |
| --- | --- | --- | --- |
| **Primary purpose** | Store large volumes of raw and diverse data. | Provide reliable analytics and ML tables over scalable storage. | Distribute data ownership across business domains. |
| **Architecture type** | Storage and processing architecture. | Data management and processing architecture. | Organizational and data ownership model. |
| **Data supported** | Structured, semi-structured, and unstructured data. | Raw and curated data organized into governed tables. | Domain-owned data products stored on shared or distributed platforms. |
| **Typical consumers** | Data engineers, data scientists, ML teams, and archival workloads. | Analysts, data engineers, data scientists, BI tools, and AI applications. | Independent business domains that produce and consume shared data. |
| **Key benefits** | Flexible, scalable, and cost-effective storage. | Combines object storage scale with transactions, schemas, and query performance. | Improves ownership, domain knowledge, agility, and reuse. |
| **Main concerns** | Weak governance can create a data swamp. | Integration, table maintenance, metadata performance, and engine compatibility. | Organizational change, inconsistent standards, and duplicated platforms. |
| **Governance model** | Usually managed by a central data or platform team. | Central governance with shared catalogs, policies, and table standards. | Federated governance with central standards and domain ownership. |
| **Best fit** | Large, diverse datasets and exploratory analytics. | BI, SQL analytics, ML, streaming, and AI using common governed data. | Large organizations with clear domains and decentralized teams. |
| **AI and Agentic AI use** | Stores documents, media, training data, logs, and raw evidence. | Provides curated tables, features, evaluation data, and current business context. | Establishes ownership and accountability for data products consumed by agents. |
| **Can be combined?** | Can provide the storage foundation for a lakehouse or data mesh. | Can operate as the shared technical platform for a data mesh. | Can use a data lake or lakehouse underneath domain data products. |

*Table 15.4 – Comparing data lake, lakehouse, and data mesh approaches*

As shown in the preceding table, a data lake and a lakehouse primarily define how you store, manage, and process data, while a data mesh defines how teams own and publish data products. Many enterprises use all three concepts together. Your decision should therefore focus on the capabilities each approach provides and how they fit the organization's operating model. Ultimately, the choice depends on aligning the architecture with your business goals, technical capabilities, and data strategy. Each architecture has its strengths, and the best choice may even be a hybrid approach, depending on your specific requirements.

## Data engineering for agentic AI

Agentic AI applications place new demands on data engineering because an agent does more than generate a response. It can retrieve enterprise information, interpret events, maintain task state, call tools, coordinate workflows, and recommend or perform actions. Each step consumes or creates data that must be accurate, up to date, protected, and traceable.

A successful model call does not guarantee a successful business outcome. An agent can still make a poor decision when it retrieves an outdated policy, uses memory from the wrong customer, receives incomplete tool results, or continues a workflow from an incorrect state. As a solutions architect, you should treat the agent's complete data path as part of the application architecture.

### Understanding the agentic AI data lifecycle

A traditional analytics pipeline usually moves data from source systems into storage, transformation, and reporting services. An agentic AI data pipeline supports a more dynamic lifecycle. The agent may retrieve knowledge, query the current business state, write workflow updates, receive tool results, and capture human feedback within a single task.

The lifecycle begins with authoritative enterprise sources. These may include databases, document repositories, SaaS platforms, event streams, operational APIs, monitoring systems, and data platforms. Controlled ingestion pipelines collect and classify the information before publishing it as governed data products.

The agent consumes these data products through retrieval services, APIs, tools, memory services, and workflow stores. During execution, it creates additional data, including plans, summaries, tool requests, approval records, evidence, and outcomes. This generated information should return through controlled pipelines rather than being written directly into trusted enterprise datasets.

### Separating authoritative data from derived AI data

You should clearly distinguish systems of record from data created for AI processing. A customer database remains authoritative for account status. An order management system remains the authoritative source for shipment and refund states. A policy repository remains authoritative for approved business rules.

Vector indexes, document chunks, embeddings, generated summaries, caches, and agent memory are derived data. You can rebuild or delete them without changing the original business records. They should retain references to their sources so that the application can verify important information before making a decision.

For example, an e-commerce refund agent may retrieve a summarized customer history from memory. **CDC** or application update events should trigger regeneration and re-indexing of affected summaries when orders, payments, or refunds change. Each memory entry should include source record versions or update timestamps, together with its last refresh timestamp, so the agent can assess freshness and identify potentially stale content. Before issuing a recommendation, the agent should still verify the order status, payment state, and previous refunds against the appropriate systems of record, since memory updates may lag behind transactions. Memory can improve continuity, but it should not replace an authoritative transaction system.

This separation also helps with correction and deletion. When a policy document changes, the data pipeline can rebuild the affected chunks and embeddings. When a customer requests deletion, the architecture can remove the related source records, derived indexes, caches, and memory in accordance with the applicable retention policy.

### Building a governed data foundation for agents

An agentic AI data foundation should support structured, semistructured, and unstructured information. Structured data may include customer accounts, transactions, inventory, configuration items, and workflow status. Unstructured data may include policies, contracts, runbooks, support tickets, emails, images, and recorded conversations.

The ingestion layer should validate the source, owner, format, classification, language, effective date, and access permissions. It should also identify corrupted files, unsupported formats, duplicate content, and missing metadata. The purpose is to prevent poor-quality or unauthorized information from entering the agent's knowledge path.

After ingestion, the platform can preserve raw evidence and publish curated data products. Each product should have an owner, a schema or content definition, quality expectations, a retention policy, and approved consumers. A data catalog should record these details, preserve lineage from the source to the datasets, and document the chunks, embeddings, and indexes consumed by the agent.

The following diagram illustrates how a governed data foundation can support Agentic AI applications while maintaining appropriate controls over source data, derived AI data, runtime state, and operational evidence.

![Figure 15.11 – Governed data engineering architecture for agentic AI](assets/fig_15_11.png)

*Figure 15.11 – Governed data engineering architecture for agentic AI*

As shown in the preceding diagram, Agentic AI data engineering begins with enterprise sources such as databases, documents, events, and APIs. Controlled ingestion pipelines collect, validate, classify, and process this information before publishing it to a governed data foundation. The foundation preserves raw evidence and creates curated data products supported by quality rules, policies, catalog metadata, and lineage.

Agent data services then use these governed products to provide retrieval, context, memory, and durable workflow state to the agent runtime. The runtime can plan a task and call approved tools, while gateways, approval workflows, and systems of record control actions that change business state. Tool results, approvals, business outcomes, and human review are captured as evidence and returned through controlled ingestion for evaluation and improvement. Identity, privacy, data quality, retention, lineage, and observability controls apply across every layer, helping you build agents that use trusted data and produce traceable outcomes.

### Preparing enterprise knowledge for retrieval

Retrieval-augmented generation is a common approach for providing current enterprise knowledge to an agent. The data pipeline extracts content from approved sources, divides it into meaningful units, creates embeddings, and publishes the results to a searchable index. However, creating embeddings is only one part of the design.

Each indexed item should retain its source identifier, owner, document version, effective date, tenant, security classification, product version, and access permissions. This metadata helps the retrieval service select information that is both relevant and permitted for the current user and task.

Chunking should follow the structure of the content. A fixed chunk size may work for simple documents, but policies, contracts, technical manuals, and tables may require structure-aware processing. A chunk should contain enough context to be useful while remaining focused enough for accurate retrieval.

You should evaluate the complete retrieval path. Measure whether the correct source appears in the results, whether the ranking is useful, whether citations point to the supporting content, and whether permission filters prevent unauthorized access. A fast vector query has little value when it returns stale, irrelevant, or restricted information.

For example, a SaaS support agent may retrieve product documentation and tenant-specific configuration. Semantic search identifies content related to the customer's question, while metadata filtering restricts the results to the correct tenant, product version, and support entitlement. Source references allow a support engineer to verify the recommendation.

### Managing context, memory, and workflow state

Agent context is the information assembled for the current model request. It may contain the user's goal, system instructions, retrieved knowledge, conversation history, tool results, workflow state, and policy constraints. The context builder should include only the information needed for the current task.

Sending excessive context can increase latency and make important instructions harder for the model to follow. You can use metadata filtering, ranking, summarization, and **context compaction** to reduce unnecessary information. Preserve links to the original evidence so that a summary does not become the only available record.

Short-term memory supports the current conversation or active task. Long-term memory may preserve approved information across sessions, such as user preferences or previous case summaries. Long-term memory requires stronger controls because stale or incorrect information can influence future decisions.

Workflow state should remain outside the model context. Store the goal, completed steps, pending actions, tool results, approvals, and final status in a durable application store. This allows the workflow to recover after a failure without repeating completed actions.

For example, if an agent has already created a support ticket before its runtime fails, the recovered workflow should read the stored task state and continue from the next step. It should not create another ticket. Durable state and idempotency controls protect the business process from duplicate actions.

### Providing real-time data to agent workflows

Many agents need current business or operational information rather than only stored documents. You can use event streams, change data capture, APIs, and low-latency operational stores to provide this information.

An inventory agent may react to a low-stock event. It can retrieve demand forecasts, inspect supplier lead times, check warehouse capacity, and review active promotions before recommending replenishment. A security agent may respond to an identity alert by checking recent sign-in activity, device state, and access changes.

You should define freshness requirements for every data source. A policy document may tolerate a short indexing delay, while payment state or inventory availability may need to be checked at the time of action. The agent should verify high-impact information against its authoritative source before changing business state.

Event-driven pipelines must also handle duplicate and out-of-order messages. Use event identifiers, timestamps, idempotency keys, checkpoints, and replay controls. Without these protections, an agent may create duplicate tickets, notifications, purchase requests, or refund actions.

### Governing tool results and agent actions

Tool calls are an important source of data in agentic AI workflows. A tool may return an account balance, delivery status, monitoring result, eligibility decision, or confirmation that an action was completed. You should capture the tool name, input, result, timestamp, identity, authorization decision, and workflow identifier.

Do not rely only on the agent's natural-language summary of a tool result. Store the structured result as evidence and record whether the action succeeded, failed, timed out, or returned a partial response. This allows the workflow to recover correctly and helps operations teams investigate incidents.

When an agent changes business state, preserve the state before and after the action. For high-risk actions, also retain the supporting evidence, policy decision, approval identity, and final outcome. This is important for financial transactions, access changes, production operations, healthcare workflows, and other regulated activities.

### Managing feedback and evaluation data

Feedback is another important Agentic AI data product. It may include user corrections, evaluator scores, escalation reasons, failed tool calls, human approvals, policy violations, and final business outcomes. This information can help you improve retrieval, prompts, policies, tools, models, and workflows.

You should not allow an agent to learn automatically from every interaction. Feedback may contain sensitive information, incorrect assumptions, unusual cases, or malicious instructions. Curate the feedback, remove unnecessary sensitive content, validate labels, and obtain the required approvals before using it for evaluation or model improvement.

Evaluation datasets should represent real business scenarios. Include common tasks, difficult cases, outdated content, conflicting sources, missing information, permission boundaries, tool failures, and approval requirements. Version the dataset and record which prompt, model, retrieval configuration, policy, and tool versions were evaluated.

For example, if support engineers repeatedly correct an agent's interpretation of a return policy, the team should investigate the complete data path. The source may be outdated, the chunk may lack important conditions, the retrieval ranking may be weak, or the prompt may not require policy evidence. Automatically training on corrected answers may hide the underlying architecture problem.

### Applying security, privacy, and data governance

Identity and permission checks should occur before data enters the model context. Output filtering alone is insufficient, as the model may already have processed information the user was not authorized to access.

Encrypt data in transit and at rest, isolate tenants, and enforce data residency and retention requirements across source data, chunks, embeddings, caches, prompts, responses, memory, workflow state, and logs. Minimize sensitive information in prompts and telemetry. Access to agent traces should be controlled because traces may contain user requests, retrieved content, and tool results.

When access is revoked, or a record is deleted, update the related indexes, caches, summaries, and memories. A deleted source document should not remain available through a vector index. This requires lineage between authoritative sources and derived AI artifacts.

Consider a healthcare prior authorization agent. The system may retrieve clinical notes and payer criteria, identify missing documents, and prepare a submission package. The pipeline must preserve patient-level permissions, protect health information, retain the correct policy version and effective date, and prevent information from one patient from entering another patient's context.

### Measuring agentic AI data health

You should define measurable service levels for the data products used by agents. Traditional metrics such as pipeline success, storage availability, and processing throughput remain important, but they do not show whether the agent received useful information.

Measure source freshness, document processing failures, duplicate content, index update delay, retrieval relevance, citation accuracy, permission-filter success, and the percentage of responses supported by approved evidence. For runtime data, monitor missing tool results, stale memory, workflow-state conflicts, duplicate events, and incomplete audit records.

You should also connect technical measurements to business outcomes. A retrieval pipeline may be available and fast yet still lead to incorrect refund decisions. An event pipeline may process every message, yet deliver inventory updates too late to prevent an out-of-stock condition.

For example, an enterprise IT agent may successfully retrieve a runbook, but it may reference an outdated service version. Monitoring only retrieval latency will not reveal the problem. Monitoring source version, effective date, citation use, remediation success, and human correction rate gives you a more complete view.

As a solutions architect, you should design the Agentic AI data layer to be an operational enterprise platform. Assign ownership, define data contracts, preserve lineage, test permission boundaries, monitor freshness, and establish processes for correction and deletion. These controls allow agents to use enterprise data effectively without turning documents, vectors, memory, and generated content into an unmanaged data environment.

## Big data architecture best practices

You learned about various big data technologies and architecture patterns in the preceding sections. Let's look at the following reference architecture diagram of a data lake, with its different layers, to learn best practices:

![Figure 15.12 – Data lake reference architecture](assets/fig_15_12.png)

*Figure 15.12 – Data lake reference architecture*

The preceding diagram depicts an end-to-end data pipeline in a data lake architecture using the AWS Cloud with the following components:

- AWS Direct Connect can provide private connectivity between an on-premises data center and AWS. For online data movement, evaluate services such as AWS DataSync and AWS Database Migration Service.
- A data ingestion layer can use Amazon Kinesis Data Streams or Amazon MSK for events, AWS Database Migration Service for relational change data capture, AWS Transfer Family for managed file transfer, Amazon Data Firehose for managed stream delivery, and AWS DataSync for file and object movement.
- Use Amazon S3 as centralized storage with layers for raw, processed, and archived data.
- Use Amazon Redshift as a cloud-native data warehouse, with Redshift Spectrum supporting the lakehouse architecture.
- Use Amazon Athena for ad hoc queries.
- Build an ETL pipeline with Spark and AWS Glue.
- Use Amazon EMR to reuse existing Hadoop scripts and other Apache Hadoop frameworks.
- Use Amazon Lake Formation for data cataloging and granular access control at the data lake level.
- AI and machine learning consumption can use Amazon SageMaker AI for features, training, evaluation, and inference, and Amazon Bedrock Knowledge Bases for managed retrieval-augmented generation where it fits the use case.

Other components include **AWS Key Management Service** (**AWS KMS**) for encryption, **AWS Identity and Access Management** (**AWS IAM**) for access control, **Amazon Macie** for sensitive-data discovery in Amazon S3, **Amazon CloudWatch** for monitoring, and **AWS CloudTrail** for auditing. Apply the same controls to vector indexes, feature stores, prompt and response logs, agent memory, and evaluation datasets.

### Validating your big data architecture

After designing your big data architecture, you should validate whether it can operate securely, reliably, efficiently, and at an acceptable cost. This review should cover the complete data lifecycle, including ingestion, storage, processing, consumption, retention, archival, and deletion. When the platform supplies data to machine learning, Generative AI, or Agentic AI applications, you should also confirm that these systems receive current, trusted, and permission-filtered information.

The following checklist maps each architectural area to the controls, evidence, and operational metrics you should review:

| **Review area** | **What you should validate** | **Evidence and metrics** |
| --- | --- | --- |
| **Security** | Classify data according to its sensitivity. Apply least-privilege access through identity and resource policies. Use centralized identity, role-based access, and single sign-on. Encrypt data in transit using TLS and at rest using managed encryption keys. Minimize direct human access to production data and record administrative and data-access activity. | Data classification coverage, access reviews, encryption status, denied requests, privileged activity, audit records, and policy violations. |
| **Data governance and quality** | Maintain a data catalog containing ownership, classification, schemas, quality status, and approved usage. Apply automated profiling and validation to identify missing, invalid, inconsistent, or duplicate records. Preserve lineage from the source through transformation and consumption. Define retention, archival, and deletion policies. | Catalog coverage, data owners, quality scores, validation failures, lineage completeness, schema changes, stale datasets, and retention-policy exceptions. |
| **Reliability** | Design batch, streaming, and transformation pipelines to recover from failure. Use checkpoints, idempotent processing, bounded retries, dead-letter queues, and event replay where appropriate. Define service-level objectives for data freshness, completeness, and processing time. Test recovery instead of assuming it will work. | Pipeline success rate, failed records, duplicate events, processing delay, recovery time, missed service-level objectives, and replay success rate. |
| **Performance efficiency** | Select storage formats based on the access pattern. Use columnar formats such as Parquet for analytical workloads where appropriate. Optimize partitioning, compression, file size, indexing, clustering, caching, and query plans. Separate workloads when streaming, business intelligence, machine learning, and operational queries have different performance requirements. | Query latency, ingestion throughput, data scanned, file count, cache effectiveness, concurrent workload performance, index refresh time, and end-to-end data availability. |
| **Cost optimization** | Match the consumption model to the workload. Ad hoc analysis, scheduled reporting, real-time processing, and low-latency queries may need different services. Separate compute from storage where possible. Apply lifecycle policies, remove unused data, optimize data scanning, and allocate costs to business domains or data products. | Cost per query, pipeline, data product, terabyte stored, and business unit. Also monitor idle compute, storage growth, data transfer, archive savings, and budget variance. |
| **Operational excellence** | Manage infrastructure, pipelines, permissions, catalogs, and monitoring configuration as code. Use orchestration services to manage dependencies, schedules, retries, and recovery. Treat schemas, data contracts, quality rules, lineage configuration, and retention policies as versioned artifacts that pass through review and automated deployment. Maintain operational dashboards and recovery runbooks. | Deployment failures, schema drift, pipeline incidents, mean time to recovery, rollback success, unresolved alerts, runbook execution, and workload health. |
| **Generative AI and Agentic AI readiness** | Preserve source identifiers, classification, ownership, tenant, permissions, timestamps, and versions for documents, chunks, embeddings, and vector indexes. Apply the user's access permissions during retrieval. Maintain evidence showing which data, model, prompt, policy, and tool results contributed to an important recommendation or action. | Retrieval quality, citation accuracy, index freshness, embedding failures, permission-filtering failures, unsupported responses, escalation rate, incorrect actions, and agent task outcomes. |

*Table 15.5 – Big data architecture validation checklist*

You should apply this checklist during initial architecture reviews and continue using it after the platform enters production. Each requirement should be supported by evidence rather than a general statement that the control exists. For example, it is not enough to state that the data platform is reliable. You should be able to show its pipeline success rate, recovery time, duplicate-event rate, data freshness, and recovery test results.

Consider an e-commerce company that uses a shared data platform for sales reporting, demand forecasting, product recommendations, and customer support. A delayed order pipeline may lead to an inaccurate business report and may also cause the agent to provide an outdated delivery status. The architecture team should therefore monitor the complete path from the order system through ingestion, transformation, storage, indexing, retrieval, and final consumption. This gives you a business view of data health instead of monitoring each technical component in isolation.

For AI workloads, you should pay particular attention to permissions and freshness. A vector search can return a technically relevant result while still exposing information that the user is not authorized to access. Similarly, a fast retrieval response is not useful when the index contains an outdated policy. Your validation should confirm that source permissions are preserved, changed documents are reprocessed, deleted records are removed from indexes, and important AI responses can be traced to their supporting evidence.

You can use the preceding checklist as a practical guide for design reviews, production-readiness assessments, and periodic architecture evaluations. It helps you move beyond confirming that individual services are running and determine whether the platform is delivering protected, reliable, current, and usable data to its consumers.

## Summary

As you learned in this chapter, data engineering connects ingestion, storage, processing, governance, and consumption. You learned how batch, change data capture, and streaming pipelines move data from applications and devices into governed data platforms. You also learned why latency, throughput, access patterns, quality, and ownership should drive technology selection.

You compared relational, NoSQL, search, object, vector, streaming, and blockchain data stores, as well as cloud storage and processing services. You learned how data lakes, lakehouses, data meshes, and streaming architectures address different organizational and workload needs.

You also learned how data engineering supports machine learning, Generative AI, and Agentic AI. Reproducible datasets, feature consistency, source provenance, permission-aware retrieval, governed memory, and feedback pipelines help AI systems produce outcomes that can be tested, explained, and improved.

The main architecture lesson is to *treat data as a governed product* rather than a by-product of applications. Separate systems of record from derived tables, features, vectors, and memory. Preserve lineage and raw evidence, publish measurable data products, and monitor the business outcome produced by each downstream consumer.

In *Chapter 16*, you will learn how to architect legacy systems. The data principles from this chapter will help you discover dependencies, protect systems of record, and modernize data movement without losing business history or control.

