# Chapter 11: Architectural Reliability Considerations

**Reliability** is the ability of a system to perform its intended function and recover when components fail. It is a business requirement because an outage can halt revenue, disrupt customer service, delay operations, and erode trust.

As a solutions architect, you should assume that infrastructure, networks, software, dependencies, data stores, and external services will fail at different times. Your architecture should contain the failure, continue essential functions where possible, and restore full service within the recovery objectives agreed with the business.

In the previous chapters, you learned how architecture patterns, cloud-native services, and Agentic AI components work. In this chapter, you will apply a reliability lens to those systems. You will define measurable targets, eliminate single points of failure, control retries and dependencies, validate recovery, and select disaster recovery strategies that align with workload criticality.

You will learn the following reliability practices in this chapter:

- Design principles for architectural reliability
- Technology selection for architectural reliability
- Improving reliability with the cloud
- Reliability considerations for Agentic AI applications

By the end of this chapter, you will be able to connect business availability and recovery needs to fault isolation, traffic management, data protection, tested recovery, and cloud resilience services.

## Design principles for architectural reliability

Reliability and high availability are related but different. Reliability measures whether the system delivers the expected outcome over time. High availability focuses on keeping a service accessible despite component failures. A reliable design combines prevention, fault isolation, graceful degradation, recovery, and learning from failure.

You should design for partial failure rather than treating the system as simply available or unavailable. A payment provider may be slow while the product catalog remains healthy. A database replica may lag while the primary remains available. The architecture should detect these conditions, protect healthy components, and preserve the most important customer journey.

High availability normally uses redundancy across independent failure domains, such as servers, Availability Zones, or regions. Redundancy alone is not enough. The failover path must have sufficient capacity, current data, a valid configuration, working credentials, and tested dependencies. Otherwise, the standby environment may exist but still fail during recovery.

The following design principles work together. Automation supports recovery, distributed design limits impact, capacity protection prevents overload, and recovery validation proves that the design works under failure conditions.

### Making systems self-healing by applying automation

Self-healing design uses health signals and automation to restore a known healthy state. Common actions include replacing an unhealthy compute instance, restarting a failed task, shifting traffic away from an impaired zone, or scaling a stateless service. The recovery action should be deterministic, bounded, and safe to repeat.

Start with signals that represent customer impact, such as successful checkout rate, request latency, queue age, failed transactions, or workflow completion. Resource metrics such as CPU and memory are useful, but they do not always show whether the customer outcome is healthy. Define the condition, automated action, timeout, maximum attempts, and escalation path before enabling remediation.

Automation can also amplify a failure if the trigger or recovery action is wrong. Use idempotent actions, concurrency limits, cooldown periods, circuit breakers, and rollback conditions. For a high-risk action, require approval or restrict automation to traffic isolation and evidence collection. *Chapter 12* covers operational monitoring and incident handling in more detail.

#### Using automation to prevent configuration drift

Reliability testing is meaningful only when the development, test, recovery, and production environments are built on consistent definitions. Infrastructure as code, configuration as code, and automated deployment pipelines reduce manual differences between environments.

Configuration drift can make a tested recovery plan fail in production. Examples include a missing route, an expired certificate, a different security policy, insufficient quota, or a manually changed database parameter. Detect drift continuously and correct it through the controlled configuration source.

Create environments from version-controlled templates and test those templates as part of the delivery process. The same approach should be used to configure health checks, alarms, backup policies, scaling rules, traffic controls, and recovery permissions.

Automation does not remove the need for review. Test the automation, restrict its permissions, and record every change. A repeatable but incorrect script can create the same defect everywhere, so use peer review, policy validation, and staged rollout.

### Creating a distributed system

A distributed architecture can improve fault isolation when services have clear boundaries and independent scaling. However, breaking an application into services does not automatically improve reliability. It also introduces network calls, distributed state, retries, and more dependencies that can fail.

For example, an e-commerce platform can keep product browsing and order history available when the recommendation service fails. Checkout should fail safely if payment authorization is unavailable, or it can accept an order only when the business has designed a valid delayed-payment workflow. The degraded behavior must protect data and customer expectations.

Use timeouts, bounded retries with exponential backoff and jitter, circuit breakers, bulkheads, asynchronous messaging, idempotency, and backpressure to control distributed failure. Retry only transient operations that are safe to repeat. A retry storm can overload a dependency that is already failing.

As you learned in *Chapter 6*, *Solution Architecture Design Patterns*, a circuit breaker stops repeated calls to an unhealthy dependency and gives it time to recover. A bulkhead limits the amount of capacity a dependency or customer can consume. Together, these patterns reduce cascading failure.

#### Containing failures and limiting blast radius

A reliable architecture limits how much of the business is affected by one fault. Separate workloads across failure domains and avoid sharing every database, queue, credential, and deployment pipeline across the whole platform. Use cells, shards, tenant partitions, accounts, clusters, or regional stacks where the business impact justifies the added complexity.

For example, a photo-sharing platform can assign user accounts to independent cells. Each cell has its own upload API, processing queue, workers, metadata database, and defined capacity limit. If a bulk import overloads one cell's database or a deployment breaks its processing workers, only the accounts assigned to that cell are affected. The router directs requests by account ID to the cell that owns the data. New accounts can be assigned to healthy cells, but existing accounts require data migration or replication before they can move. The cell therefore defines boundaries for failures, deployments, capacity, and data ownership.The routing layer can stop sending new traffic to the unhealthy cell while the team recovers it. Cell boundaries should include data ownership, capacity, observability, and deployment controls, not only compute instances.

### Monitoring and adding capacity

Resource saturation, dependency quotas, and unbounded queues are common causes of reliability incidents. A service may still be running even when it is too overloaded to perform useful work.

Capacity planning should include normal demand, seasonal peaks, failover demand, retry traffic, and the loss of a failure domain. If a workload requires three instances during normal operation, three total instances may not be enough if one zone fails or traffic is shifted during maintenance.

Design the workload to scale before saturation and to shed low-priority work when capacity is exhausted. Protect critical requests with reserved capacity, queue limits, admission control, rate limits, and priority classes. Cloud platforms provide on-demand infrastructure, managed scaling, service quotas, and multiple failure domains. These capabilities reduce provisioning delay, but you still need to request sufficient quotas, verify regional capacity assumptions, and test scaling speed.

Cloud platforms provide on-demand infrastructure and managed scaling, but service quotas still limit how far a workload can scale. Some AWS quotas are adjustable, often called **soft limits**; non-adjustable quotas, or **hard limits**, require a change in design. For example, an online retailer may configure Amazon EC2 Auto Scaling to add servers during a holiday sale. If its account reaches the regional On-Demand vCPU quota, additional instances cannot launch even though the scaling policy calls for them. The architect should estimate peak capacity, request an adjustable quota increase in advance, and test how quickly the application scales. By contrast, a job that exceeds the 15-minute limit for a standard AWS Lambda invocation must be divided into shorter steps or moved to another runtime; a quota increase will not extend that limit.

During failover, the surviving environment must absorb the transferred workload. Monitor available capacity and queue age, not only current utilization. A recovery plan that depends on scaling should prove that the required capacity can be obtained within the **recovery time objective** (**RTO**).

Use historical traffic and business calendars to add capacity ahead of known peaks, such as a scheduled retail sale. For changing demand, scale dynamically using live signals such as requests per instance, CPU or memory utilization, and queue backlog per worker. Set scaling targets below the point where load testing shows performance begins to deteriorate, and allow time to detect demand and start new capacity. Monitor response time, error rates, and queue age against the application's service objectives to check whether scaling is working. When demand falls, scale in gradually to avoid repeatedly adding and removing capacity.

If traffic rises faster than capacity becomes available, limit lower-priority work, such as product recommendations, and protect checkout and payment requests with bounded queues and admission control. This allows essential functions to continue while the system scales.

### Performing recovery validation

A recovery design is only a hypothesis until you test it. Validate backups, failover, dependency behavior, permissions, DNS changes, data integrity, and the time required for people to make decisions. Test both the technical recovery and the business process that depends on it.

Use controlled fault injection and game days to test realistic failures, such as loss of an instance, zone, dependency, network path, credential, or quota. Start in a test environment, define a steady-state measure, limit the target scope, and configure stop conditions. AWS Fault Injection Service is one managed example for running controlled experiments on AWS workloads.

Recovery testing should measure two objectives: RTO and RPO. The **recovery time objective** (**RTO**) is how long a critical service can remain unavailable; the **recovery point objective** (**RPO**) is how much recent data the business can afford to lose. If a failure occurs at 2:00 p.m., an RTO of 30 minutes means the service must be usable by 2:30 p.m. An RPO of five minutes means recovery must reach a consistent data state no older than 1:55 p.m. These targets should come from a business impact analysis for each workload, rather than from a single target for an entire industry.

For planning purposes, a bank's payment service might target recovery within 5–15 minutes with near-zero loss of committed transactions. An insurer's claims intake service during a catastrophe might target a one-hour RTO and an RPO of a few minutes, while an internal claims reporting job may tolerate longer. A public-sector administrative system may have an RTO measured in hours, whereas a defense system supporting an essential mission may need continuity or recovery within minutes and minimal loss of authoritative data. These are illustrative targets, not sector-wide requirements; the consequences of interruption and data loss determine the actual objectives.

Automate periodic restore tests, validate transactions and application data after restoration, and record the achieved RTO and RPO. A successful backup job does not prove that users can resume work within the required time.

## Technology selection for architectural reliability

To achieve reliability, the workload must deliver its required business function within defined availability, latency, throughput, RTO, and RPO targets. The design depends on the failure's blast radius. High availability uses redundancy and failover to limit interruptions from a component or site failure. Fault tolerance keeps the required function operating when a defined component fails. Disaster recovery restores service and data after a larger event, such as loss of a site or Region, within its RTO and RPO. Business continuity keeps essential operations running during the disruption, potentially through an alternate channel or manual process. None of these means failure is impossible.

Capacity must also survive the failures the architecture claims to tolerate. If traffic is split evenly across two sites with no spare capacity, losing one leaves only half the normal capacity. The service may remain reachable while missing its latency or throughput targets. Use N+1 or N+2 capacity for specified component failures, and ensure the surviving site can absorb the required traffic or scale up within the recovery target. Test failover with realistic load and check shared dependencies, such as identity, networking, and data stores, for single points of failure.

### Defining service-level objectives and error budgets

Start with the customer outcome you need to protect. A **service-level indicator** (**SLI**) measures that outcome, such as the percentage of successful checkout requests completed within a target time. A **service-level objective** (**SLO**) defines the target for that indicator over a measurement period. The external service-level agreement may include contractual consequences, while the internal SLO guides engineering decisions.

The difference between the SLO target and perfect service is the error budget. For example, a 99.9% monthly availability objective allows about 43 minutes and 12 seconds of unavailability in a 30-day month. The budget should be measured by meaningful customer requests and agreed-upon exclusions, not only by server uptime.

Error budgets help you balance change and reliability. If a service consumes its budget quickly, you may pause risky changes and prioritize reliability work. *Chapter 12* explains operational measurement in more detail, while this chapter uses the objective to shape redundancy and recovery design.

### Planning the RPO and RTO

RTO and RPO are recovery objectives derived from business impact analysis. They should not be selected only because a technology can provide them. Define the maximum tolerable interruption, data loss, customer impact, regulatory constraint, and manual work required after recovery.

The RPO is the maximum acceptable amount of data loss measured in time. If an order system has an RPO of 15 minutes, the business accepts that up to 15 minutes of committed changes may need to be reconstructed after a qualifying failure. The backup or replication design must meet that objective.

The RTO is the target time to restore the required business service after a disruption. It includes detection, decision-making, data recovery, infrastructure recovery, validation, traffic movement, and communication. The following diagram illustrates the difference between RTO and RPO:

![Figure 11.1 – RTO and RPO](assets/fig_11_01.png)

*Figure 11.1 – RTO and RPO*

In the preceding diagram, a failure occurs at 10 a.m., and the latest usable recovery point is at 9 a.m. Restoring to that point results in one hour of potential data loss, so the achieved RPO is one hour.

If the system is restored and validated by 10:30 a.m., the achieved recovery time is 30 minutes. Both values should be compared with the objectives agreed with the business.

Do not assume that a vendor recovery estimate is your application RTO. You must include dependent services, identity, secrets, network routes, data validation, and the time needed to resume traffic safely.

Different business capabilities may need different objectives. An e-commerce company may restore checkout before recommendations and analytics. A bank may restore account access before historical reporting is completed. Tier workloads by business impact and validate each tier independently.

### Replicating data

Replication and backups support different recovery paths. Many managed databases and file systems can maintain a replica in another site or Region. If the primary system fails, the workload can switch to a healthy replica and redirect requests. Replication lag determines how much recent data may be lost; failure detection, promotion, and traffic routing affect how long recovery takes. A replica can also suffer accidental deletion, data corruption, or malicious changes, so it cannot replace a backup.

Scheduled backups and point-in-time recovery preserve earlier states. If bad data has reached every replica, contain the incident, identify a known-good recovery point, restore it, and validate the data and application before resuming normal operations. The team may then need to replay or reconcile legitimate transactions made after that point. Set backup frequency and retention according to the RPO, and test the full restore process against the RTO. Critical workloads generally need both replication for rapid failover and protected backups for recovery from data damage.

Choose replication based on required consistency, acceptable data loss, write latency, distance, and failover behavior. You should also define how the recovered system prevents split-brain writes and how data is reconciled after failback.

#### Synchronous versus asynchronous replication

Synchronous replication puts the replica on the application's write path. The primary sends a transaction's log record to the required replica and waits for acknowledgment before reporting a successful commit. This protects acknowledged writes if the primary fails, giving a very small RPO within the designed failure scope. The wait also adds network and replica storage time to each commit. Under heavy load or when the replica slows, commit latency can rise and transaction throughput can fall; the database's configuration determines what happens if the replica cannot acknowledge writes.

Asynchronous replication acknowledges the primary write before the secondary copy is fully current. It supports longer distances and lower write latency, but replication lag can lead to potential data loss during failover. Monitor lag against the workload RPO.

For example, Amazon RDS Multi-AZ deployments maintain a synchronous standby for high availability, while read replicas generally use asynchronous replication. Exact behavior and failover capabilities vary by database engine and deployment type, so validate the selected service rather than applying a single assumption across all databases.

The following diagram compares synchronous and asynchronous replication. Synchronous replication waits for the required acknowledgment, while asynchronous replication allows a lag between the primary and replica:

![Figure 11.2 – Synchronous and asynchronous data replication](assets/fig_11_02.png)

*Figure 11.2 – Synchronous and asynchronous data replication*

Let's explore some data replication methods for the synchronous and asynchronous approaches.

#### Replication methods

Replication can be implemented at different layers. The right layer depends on the workload, recovery granularity, supported platforms, data consistency needs, and how much application awareness is required:

- **Storage-native replication**: The storage platform copies blocks, files, or objects between compatible systems. It can reduce host overhead, but recovery remains dependent on storage compatibility, consistency groups, and application-aware snapshots. Use storage-native replication when the storage service can preserve the required ordering and when the recovery site supports the replicated format. Test application consistency rather than assuming that a crash-consistent storage copy is sufficient.
- **Database-native replication**: The database engine replicates transactions or changes to a standby, read replica, or regional copy. This provides application-aware recovery, but you must understand replication lag, promotion, endpoint changes, and failback.
- **Host or block-level replication**: Software captures changes from a server or volume and copies them to a recovery environment. This is useful for heterogeneous infrastructure and legacy applications. AWS Elastic Disaster Recovery is one managed example for continuous block-level replication and recovery drills. Host-based replication adds an agent and consumes network and compute resources on the source system. Validate operating system support, encryption, bandwidth, point-in-time recovery, and application consistency.
- **Hypervisor or image-based replication**: The platform copies virtual machines, disks, and configuration between compatible environments. It can simplify recovery for virtualized workloads, but database consistency, network identity, licensing, and startup order still require application-level planning.

As you learned in Chapters 6 and 7, availability patterns and cloud-native design reduce the effect of component failure. Disaster recovery extends that design to handle larger disruptions and provides a controlled way to restore business services.

### Planning disaster recovery

**Disaster recovery** (**DR**) restores critical business services after a disruption that exceeds the capacity of normal high-availability mechanisms. The disruption may affect a data center, cloud region, identity provider, network path, data set, or administrative control plane.

> **Note:** When planning for DR, consider operational disruptions such as power, network, and heating or cooling failures; physical security breaches; fires; floods; and human error.

Begin with a business impact analysis. Identify critical capabilities, dependencies, required recovery order, decision authority, communication needs, and the financial or regulatory effect of extended interruption. A DR plan is not only a second site. It includes people, data, credentials, runbooks, capacity, and evidence that the plan works.

The following four DR strategies represent increasing readiness and normally decreasing RTO and RPO:

- Backup and restore
- Pilot light
- Warm standby
- Multi-site active-active

As shown in the following diagram, stronger recovery objectives generally require more continuous availability, data replication, automation, and testing. Choose the least complex strategy that meets the business objectives:

![Figure 11.3 – The spectrum of DR options](assets/fig_11_03.png)

*Figure 11.3 – The spectrum of DR options*

Define explicit failover triggers and authority. A regional impairment, ransomware event, data corruption, or prolonged dependency outage may require different recovery actions. The decision should consider customer impact, data integrity, recovery readiness, and the risk of moving traffic to an unverified environment.

The following sections explain the four strategies. Cloud services can automate much of the infrastructure, but your application dependencies and recovery procedures still need validation.

#### Backup and restore

Backup and restore keep recoverable copies of data and configuration without running a complete standby application. A backup plan may begin with a full backup, then capture only changed data in incremental backups to reduce backup time and storage use. For databases, transaction logs can support **point-in-time recovery**, allowing the team to restore to a selected moment before an accidental deletion or corruption. These methods reduce potential data loss but do not guarantee zero loss: the latest recoverable point depends on how recently changes were protected. Amazon RDS, for example, uploads transaction logs about every five minutes and reports its latest restorable time.

The following diagram illustrates the basic concept of storing recoverable copies outside the primary environment. In a modern cloud design, you can use AWS Backup, service-native snapshots, Amazon S3 storage classes, cross-account copies, and cross-Region copies according to the workload requirements:

![Figure 11.4 – Data backup from on-premises infrastructure to AWS](assets/fig_11_04.png)

*Figure 11.4 – Data backup from on-premises infrastructure to AWS*

The diagram shows backup files created on an on-premises server and copied to Amazon S3. A backup application can upload them directly over HTTPS, or an on-premises AWS DataSync agent can transfer files from a supported share. Route 53 resolves the application's domain name for users and is separate from the backup path. For large offline transfers, evaluate AWS Data Transfer Terminal using your own storage device.

A complete backup strategy should cover the following areas:

- **Backup scope and isolation**: Protect application data, configuration, infrastructure definitions, secrets metadata, and required system images. Store copies in an independent account, subscription, project, region, or security boundary, depending on the threat model.
- **Recovery environment**: Keep version-controlled infrastructure templates and tested machine or container images. Verify that dependencies, certificates, keys, licenses, and service quotas will be available during recovery.
- **Restore validation**: Automate periodic restores into an isolated environment and verify data integrity and application function. AWS Backup restore testing is one managed example that can schedule restore tests and measure restore duration.
- **Traffic and failover procedure**: Define health criteria, DNS or global routing changes, certificate coverage, session handling, cache behavior, and the conditions for returning traffic to the primary environment.
- **Recovery runbook**: Document the recovery sequence, owners, approval points, validation checks, rollback or failback steps, and communication process. Keep the runbook with the recovery environment and test it regularly.

Backup success, restore success, and business recovery are separate checks. A restored database is not enough if the application cannot authenticate users, connect to dependencies, or process a transaction. Measure the achieved recovery time from incident declaration through validated service restoration.

Backup and restore are suitable when the business accepts a longer RTO and an RPO that depends on the backup frequency. It is also a foundation for other strategies, because replication alone cannot restore a clean state from earlier corruption or ransomware.

#### Pilot light

The pilot light strategy keeps the most time-consuming or data-critical components ready in the recovery environment, while the remaining application capacity is created during recovery. The name comes from a small flame that remains ready to start the larger system.

You may continuously replicate the database or server volumes and keep network, identity, infrastructure templates, images, and automation ready. During recovery, the workflow provisions application capacity, validates the stack, and redirects traffic.

The following diagram shows a pilot light DR pattern. In this case, the database is replicated into AWS, with Amazon EC2 instances of the web servers and application servers ready to go but not currently running:

![Figure 11.5 – Pilot light replication to a recovery site](assets/fig_11_05.png)

*Figure 11.5 – Pilot light replication to a recovery site*

Pilot light improves recovery time because the data and selected core services are already prepared. However, components created during the event can still fail due to missing permissions, insufficient capacity, image drift, or changes in dependencies. Recovery drills must exercise the complete startup path.

For AWS examples, AWS Database Migration Service can support selected database migration and replication scenarios, Amazon S3 File Gateway can provide file-based access backed by S3, and AWS Elastic Disaster Recovery can continuously replicate supported servers. Select the service according to the workload and recovery objective.

> **Note:** For database replication and change data capture, third-party products include Qlik Replicate, Quest SharePlex, Precisely Connect, and Jumpmind SymmetricDS. Evaluate their supported sources and targets, replication lag, consistency guarantees, and failover behavior against the workload's recovery objectives.

If the primary system fails, as shown in the following diagram, you can start up the Amazon EC2 instances with the latest copy of the data. Then, you redirect Amazon Route 53 to point to the new web server:

![Figure 11.6 – Recovery using the pilot light strategy](assets/fig_11_06.png)

*Figure 11.6 – Recovery using the pilot light strategy*

If a disaster occurs, follow these steps for the pilot light method:

1. Start the application and web servers that were in standby mode, then scale out the application servers horizontally using a load balancer.
2. Vertically scale up the database instance that was running at low capacity.
3. Shift traffic through the approved DNS or global traffic management control after the recovery stack passes health and business validation.

A pilot light normally has a shorter RTO than backup and restore, but the actual time depends on provisioning, startup order, validation, and traffic movement. The RPO depends on the selected replication method and current replication lag.

#### Warm standby

Warm standby maintains a complete, working copy of the application at reduced capacity. The recovery environment continuously receives required updates and can serve health checks or controlled traffic before a disruption.

Because the full stack is already running, warm standby reduces provisioning risk and recovery time compared with pilot light. The design must still prove that it can scale to the required load and that all dependencies can support the transferred traffic.

Size the standby based on the RTO, expected failover load, scaling speed, and available capacity. Do not assume that a small standby can always obtain enough capacity during a regional event.

Avoid using the recovery environment for development or destructive testing unless isolation and reset procedures preserve recovery readiness. A shared standby can drift or contain test data, making it unsafe for production failover.

The following diagram shows a primary environment and a lower-capacity warm standby. Health checks and traffic management determine when the recovery environment is ready to receive production traffic:

![Figure 11.7 – Warm standby running at reduced capacity](assets/fig_11_07.png)

*Figure 11.7 – Warm standby running at reduced capacity*

Unlike pilot light, warm standby keeps the required application components running at the DR site. The standby database maintains a complete copy of the data, with storage sized for the full dataset. However, in warm standby, you run all necessary components 24/7, but they do not scale up for production traffic.

Continuously validate warm standby readiness with synthetic transactions, configuration checks, replication-lag alarms, and scheduled failover exercises. Sending a small amount of production traffic can provide evidence when the application and data model support it, but it is not a substitute for a complete recovery test.

As shown in the following diagram, during the unavailability of the primary environment, your router switches over to the secondary system, which is designed to automatically scale its capacity up in the event of a failover from the primary system:

![Figure 11.8 – Recovery using the warm standby strategy](assets/fig_11_08.png)

*Figure 11.8 – Recovery using the warm standby strategy*

Suppose a failure occurs in the primary site. In that case, you can take the following approach:

1. Transfer critical production traffic to the DR site by increasing routing from 5% to 100% in the secondary site. For example, in banking, restore the customer-facing website first to keep it available.
2. Scale up the environment that was running at low capacity. You can apply vertical scaling for databases and horizontal scaling for servers.
3. As the environment scales, transfer lower-priority background workloads, such as warehouse management and shipping.

Infrastructure as code and recovery orchestration help keep the standby consistent and repeatable. Managed and third-party recovery services can support replication and failover, but you remain responsible for application validation, identity, networking, data integrity, and failback.

Warm standby provides faster recovery than a pilot light for many workloads, but it requires continuous maintenance and testing. The RPO still depends on replication, and the RTO includes scaling, validation, and traffic movement.

#### Multi-site

A multi-site strategy runs the application at production-ready capacity across multiple sites or regions. It can provide a very short recovery time, but near-zero RTO and RPO are not automatic. Shared identity, data, network, deployment, or control-plane dependencies can still prevent recovery.

As shown in the following diagram, multi-site is the next level of DR, with a fully functional system running in the cloud at the same time as on-premises systems:

![Figure 11.9 – Multi-site active-active workload](assets/fig_11_09.png)

*Figure 11.9 – Multi-site active-active workload*

An active-active design can serve traffic from multiple sites during normal operation. An active-passive design keeps a full-capacity secondary site ready to receive traffic. Both require tested traffic controls, data consistency, duplicate-request handling, and a clear failback process.

Global load balancers and DNS services can direct traffic based on health, latency, geography, or operator control. On AWS, Amazon Route 53 health checks and failover routing can direct requests from a primary Region to a healthy standby Region. AWS Global Accelerator is another option when the application needs static IP addresses and traffic control across regional endpoints. Before shifting traffic, the recovery workflow should verify that the standby is ready and has enough capacity to serve the workload.

Use infrastructure as code to keep regional stacks consistent while allowing intentional regional differences, such as service endpoints and data residency controls. Monitor configuration drift, capacity, quotas, replication lag, and dependencies that are outside the failover boundary.

Multi-site architecture adds the most coordination and data complexity. Use it when business impact justifies the design and when the application can operate correctly during partitions, delayed replication, and regional recovery.

Measure the achieved RTO and RPO through regular failover and failback exercises. A fast traffic switch is not a successful recovery unless customers can complete the required business transaction with the correct data.

The next section explains how load balancing and traffic management support recovery.

### Load balancing and traffic management

Load balancing improves reliability by distributing requests across healthy targets and removing unhealthy targets from service. Configure health checks around the function a target must perform, not only whether its process is running. For example, a checkout target may be unhealthy if it cannot reach the order database even when its web server still returns a basic status page.

Use local load balancing across instances or zones and global traffic management across regions or sites. Define connection draining, session behavior, DNS time-to-live, health thresholds, and failover precedence. Aggressive health checks can remove healthy capacity during a temporary dependency issue, while slow checks can keep sending traffic to a failed target.

Traffic movement should be observable and reversible. Use readiness checks and safety rules to confirm that the destination has capacity, current data, valid certificates, and healthy dependencies before switching. During a partial failure, route only the affected workload when possible, rather than moving every customer and service.

### Applying best practices for DR

Use the following practices to keep the DR design ready:

- **Recover by business priority**: Restore the smallest set of capabilities needed to deliver the critical business outcome, then recover supporting and lower-priority functions in the agreed order.
- **Protect and classify recovery points**: Apply retention, encryption, cross-account or cross-region copies, and immutability in accordance with business and regulatory requirements. Use current Amazon S3 Glacier storage classes or equivalent archival services for long-term retention. Verify the exact regulation rather than applying a single retention period to every data set.
- **Verify hidden dependencies**: Confirm that licenses, certificates, DNS, identity providers, keys, secrets, third-party APIs, network connectivity, and service quotas will work in the recovery environment.
- **Validate recovery capacity**: Test whether the destination can scale within the RTO and whether databases, queues, and external dependencies can handle failover traffic.
- **Test restores and business transactions**: Schedule recovery exercises and validate restored data, application startup, authentication, integration, and an end-to-end customer transaction.
- **Run game days and fault injection**: Practice realistic failures with a defined scope, stop conditions, observers, and rollback plan. Record actual recovery times, decision delays, and gaps in the runbook.
- **Maintain readiness**: Monitor replication lag, backup success, restore-test results, configuration drift, standby health, quotas, and recovery credentials. A DR environment that is not maintained becomes less reliable over time.

A reliable DR program integrates business objectives, protected data, recovery automation, traffic control, and regular test evidence. The final sections apply this discipline to cloud services and Agentic AI systems.

## Improving reliability with the cloud

Cloud platforms provide multiple failure domains, elastic capacity, managed data protection, and recovery automation. These capabilities make reliable design easier to implement, but they do not make every workload reliable by default. You still need to select failure boundaries, recovery objectives, traffic controls, and test methods.

Use Availability Zones for failures within a region, and multiple regions when business requirements justify regional recovery. A multi-region design should remove hidden regional dependencies in identity, secrets, build artifacts, data, DNS, certificates, and administration.

Services such as AWS Resilience Hub can assess an application's resilience posture against defined goals and provide recommendations. Treat the assessment as design evidence, then validate it through testing. Architecture analysis cannot prove that people, data, and applications will recover correctly.

Managed testing can make recovery validation repeatable. AWS Fault Injection Service can inject controlled faults with stop conditions. AWS Backup restore testing can schedule restores and measure their duration. AWS Elastic Disaster Recovery supports non-disruptive recovery drills for supported servers.

Amazon Application Recovery Controller can support zonal and regional recovery through capabilities such as zonal shift, routing control, readiness checks, and Region switch. Use safety rules and explicit authority so that traffic movement does not create an unsafe active-active state.

Keep recovery configuration under version control and evaluate changes against the workload's resilience objectives. Reliability checks should be part of architecture review and delivery, while *Chapter 14* explains deployment and DevOps practices in more detail.

Cloud-native services can reduce infrastructure management, but each managed service still has quotas, regional availability, backup behavior, consistency characteristics, and failure modes. Read the service-specific reliability guidance and design fallback behavior for critical dependencies.

Reliability is a continuous architecture activity. Review objectives when the business changes, test recovery after material architecture changes, and use incident findings to improve fault isolation and recovery. The next section applies these principles to Agentic AI applications.

## Reliability considerations for agentic AI applications

As you learned in *Chapters 4* and *8*, an Agentic AI application is not only a model call. It combines foundation models, retrieval, memory, workflows, tools, APIs, human approval, and operational monitoring. Reliability must cover the complete task, not only whether the model endpoint returned a response. A successful model response is not useful if the agent used stale context, repeated a payment, lost workflow state, skipped an approval, or claimed that a tool action completed when it actually failed.

When you design reliability for Agentic AI, you need to think in terms of task completion. In a traditional application, a request may call a database, apply business logic, and return a result. In an Agentic AI system, one user request may trigger multiple model calls, retrieval steps, tool calls, workflow transitions, policy checks, and human approvals. Each step can fail independently. This means reliability is not only about uptime. It is also about correctness, recovery, consistency, and evidence.

The following diagram illustrates a reliability architecture for an Agentic AI incident-response agent. The same pattern can apply to customer support, banking operations, healthcare prior authorization, SaaS operations, or enterprise IT workflows.

![Figure 11.10 – Reliability architecture for an agentic AI incident-response agent](assets/fig_11_10.png)

*Figure 11.10 – Reliability architecture for an agentic AI incident-response agent*

In this architecture, an incident event starts a governed workflow. The workflow control layer owns state, retries, timeout rules, and approval steps. The agent runtime plans the investigation and requests approved actions. The model gateway controls model invocation and can route eligible requests across supported Regions when the platform supports it. The retrieval and memory layer provides trusted runbooks, recent incident history, and deployment context. The tool gateway controls access to operational systems and ensures that state-changing actions use idempotency keys. The checkpoint store records workflow state, tool results, approvals, and evidence so the system can recover without repeating completed steps.

### Understanding reliability in agentic AI systems

The first reliability principle is to separate model-response success from business-task success. A model may return a fluent answer, but the task may still fail. For example, an IT incident agent may correctly summarize a runbook but fail to create an incident ticket. A customer support agent may draft the right refund explanation but fail to submit the refund request. A procurement agent may identify the right supplier but lose the approval status before creating the purchase request.

As a solutions architect, you should define reliability from both the user and business perspectives. For an incident response agent, the goal may be to reduce mean time to acknowledge an alert, collect evidence, recommend mitigation, and avoid duplicate or unsafe remediation. For a refund agent, the goal may be to apply policy consistently, update the financial system at most once, and provide a clear audit trail. These outcomes are stronger reliability measures than model availability alone.

You should also define what partial success means. If the agent cannot retrieve monitoring data, can it still summarize the ticket? If the model provider is throttled, can the system move the case to a queue? If a tool is unavailable, should the workflow wait, retry, or route the task to a human? These decisions should be part of the architecture, not hidden inside the prompt.

### Designing for fault tolerance and self-healing agents

Agentic AI systems depend on many services. Foundation model APIs, retrieval stores, vector indexes, memory services, tool gateways, workflow engines, identity systems, and enterprise APIs can be throttled, slow, unavailable, or inconsistent. You should define a timeout and failure policy for each dependency. A slow retrieval system should not block the whole workflow forever. A failed tool should not cause the agent to claim that an action was completed. A model timeout should not erase the task state.

Use circuit breakers, bounded retries with backoff and jitter, concurrency limits, queues, and graceful degradation. Retries are useful for temporary failures, but they can create business damage when the action changes state. Do not retry a state-changing tool unless the operation is idempotent or uses a unique request key. For example, if an incident agent creates a ticket and the response times out, the retry should use the same incident key. The ticketing tool should return the existing ticket instead of creating a duplicate.

A self-healing agent workflow should recover to a known safe state. If a retrieval service is unavailable, the agent can return a partial answer and say that the policy document could not be verified. If the refund tool is unavailable, the agent can summarize the case and place it into a review queue. If the model endpoint is throttled, the workflow can retry later, route to an approved alternative model, or move the task to asynchronous processing. The important point is that fallback should preserve trust. It should not hide failure from the user or from operations teams.

Model routing can improve resilience when an approved alternative model, Region, or inference path can complete the task. For example, Amazon Bedrock cross-Region inference uses inference profiles to route eligible inference requests across supported Regions. This can help increase available throughput for supported workloads. However, you must validate prompt compatibility, tool schemas, safety behavior, context limits, latency, output quality, data residency, and destination-Region policies before treating model routing as a reliability control.

### Redundancy, checkpointing, and failover strategies

Agentic AI workflows need a durable state. Do not rely only on the model context window to remember what happened. Store the user goal, workflow state, completed actions, tool results, approvals, evidence, and current decision point outside the model. A durable workflow engine, such as AWS Step Functions or an equivalent workflow service, can help you manage long-running tasks, retries, parallel steps, human callbacks, and recovery from failures.

Checkpoints should be created before and after important actions. Before a state-changing tool call, store the planned action, required approval, request identifier, and evidence. After the tool call, store the result, timestamp, tool response, and whether the action completed. This allows the workflow to resume safely if the runtime fails between steps.

Consider an enterprise IT incident agent. The agent receives an alert, retrieves the runbook, checks recent deployments, queries monitoring systems, opens an incident ticket, and recommends remediation. If the runtime fails after opening the ticket, the recovered workflow should read the checkpoint and continue from the next step. It should not create another ticket. If the workflow fails after recommending remediation but before human approval, it should resume at the approval step rather than rerunning the entire investigation.

Failover also needs careful design. You may run the agent runtime in multiple Availability Zones. You may store checkpoint state in a highly available database. You may keep retrieval indexes replicated or rebuildable. You may use queues to buffer work when a downstream system is unavailable. However, redundancy must not create split-brain behavior. Only one workflow owner should decide whether a task is complete, retried, compensated, or escalated.

### Ensuring consistency in multi-agent orchestration

Multi-agent systems introduce additional reliability challenges. One specialist agent may finish while another times out. Two agents may update the shared state at the same time. A risk agent may say that a case requires human review, while a policy agent says the action is allowed. If you do not clearly coordinate the design, the system may produce inconsistent decisions.

You should define ownership for every state field. For example, the monitoring agent may own telemetry findings, the deployment agent may own recent change analysis, the runbook agent may own remediation options, and the coordinator may own the final recommendation. Shared state should be versioned. Message schemas should be validated. Each agent should return evidence, status, confidence, and open questions in a predictable structure.

Do not allow every agent to retry or compensate independently. The coordinator or workflow engine should track task status, deadlines, duplicate messages, and required evidence. If a critical specialist is unavailable, the workflow should return a partial result or escalate. It should not silently treat missing evidence as approval.

For example, in a SaaS incident response workflow, one agent may inspect logs, another may check database health, and another may review recent deployments. If the deployment review times out, the coordinator should mark the recommendation as incomplete and route it to the incident commander. This is more reliable than providing a confident remediation plan without evidence of deployment.

### Testing for reliability and failure scenarios

Reliability testing for Agentic AI should include both technical failure and business outcome validation. Test model throttling, malformed model outputs, retrieval timeouts, stale memory, duplicate events, unavailable tools, expired credentials, workflow restarts, and human approval delays. You should also test what happens when the model returns a response that does not match the required schema, when the retrieved context is incomplete, or when two tools return conflicting evidence.

Use production-like scenarios and replayable test cases. For an IT incident agent, simulate a monitoring alert, an unavailable logging service, a slow deployment API, and a duplicate event. Verify that the workflow does not create duplicate tickets, does not repeat unsafe remediation, and does not mark the case complete without required evidence. For a refund workflow, verify that the customer received the correct decision, the financial system changed at most once, the approval was recorded, and the audit trail explains what happened.

Fault injection can help you prove reliability assumptions. A service such as AWS Fault Injection Service can inject controlled faults with defined stop conditions, allowing teams to test recovery behavior safely. You should start with low-risk environments and clearly define the steady-state condition, scope, stop condition, and rollback plan. The goal is not to break the system for its own sake. The goal is to prove that the workflow detects failures, assesses impact, recovers safely, and provides operators with sufficient evidence to respond.

You should monitor reliability with task-level metrics. Useful measures include task success rate, task completion time, duplicate-action rate, retry rate, timeout rate, escalation rate, tool failure rate, recovery success rate, and the percentage of completed tasks with required evidence. For Agentic AI, a dashboard that only shows model latency and token errors is incomplete. You need to see the complete workflow path.

Reliable Agentic AI design requires you to treat the agent as part of a production system. The model supports reasoning and language, but the architecture must manage state, dependency failures, tool execution, recovery, consistency, testing, and operational evidence. When you design this correctly, the agent can fail safely, recover predictably, and support real business workflows without creating hidden reliability risk.

## Summary

As you learned in this chapter, reliability begins with business outcomes and measurable objectives. You learned how self-healing automation, failure isolation, capacity protection, graceful degradation, and controlled retries help a system continue operating during partial failure.

You learned how SLOs, error budgets, RTO, and RPO guide technology choices. You compared synchronous and asynchronous replication and saw why critical workloads need both replication and protected recovery points. You also learned that backup success is not enough; you must test restoration and validate the business service.

You explored backup and restore, pilot light, warm standby, and multi-site recovery strategies. You also learned how load balancing, global traffic management, immutable backups, readiness checks, game days, and fault injection strengthen confidence in recovery.

You applied the same reliability principles to Agentic AI applications by controlling dependency failures, preserving durable workflow state, using idempotent tools, coordinating partial multi-agent results, and testing end-to-end task recovery.

Reliable operations must support reliable architecture. In *Chapter 12*, *Operational Excellence Considerations*, you will learn how monitoring, alerting, runbooks, incident response, automation, and continuous learning help teams operate the architecture daily.

