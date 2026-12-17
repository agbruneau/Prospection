# Chapter 12: Operational Excellence Considerations

**Operational excellence** is the ability to run and improve a workload through clear processes, automation, observability, and continuous learning. It is not limited to keeping servers running. It includes how teams deploy changes, detect issues, respond to incidents, update runbooks, review failures, and improve the system over time.

As applications become more distributed across cloud services, APIs, data platforms, and Agentic AI workflows, operations become a design concern from the beginning. A well-designed solution should be measurable, supportable, recoverable, and easy for operations teams to understand. If the operations team cannot observe the system or safely modify it, the architecture will pose a risk even when the application works during testing. Operational excellence should be implemented across every component and layer of architecture. In modern cloud-native and agentic systems, there are many moving parts, including containers, serverless functions, event streams, workflow engines, model endpoints, retrieval systems, tool gateways, and third-party APIs. Your design should make these moving parts visible and manageable.

Your operations team needs monitoring, alerting, incident response, automation, runbooks, and post-incident learning to protect business flow. Operational issues often require coordination across product, engineering, security, infrastructure, data, and support teams. Good architecture reduces confusion by making ownership, telemetry, escalation, and recovery paths clear.

In this chapter, you will learn design principles for operational excellence. You will understand how to select technologies for operability, improve monitoring and incident response, support CloudOps practices, and operate **Generative AI** (**GenAI**) and Agentic AI workloads safely in production. The chapter covers the following topics:

- Design principles for operational excellence
- Selecting technologies for operational excellence
- Driving operational excellence for Agentic AI applications
- Achieving operational excellence in the public cloud
- Driving efficiency with CloudOps
- Building AIOps for Agentic AI application operations

By the end of this chapter, you will understand various processes and methods for achieving operational excellence. You will learn how to apply automation, observability, incident response, runbooks, operational analytics, auditing, and CloudOps practices throughout application design, implementation, and post-production operations.

## Design principles for operational excellence

Operational excellence is about running your application with as little interruption as possible to maximize business value. It is about applying continuous improvement to make the system efficient.

The following sections describe the standard design principles that can help you strengthen your system's maintainability. These principles are closely related and complement one another.

### Automating manual tasks

Technology moves fast, and IT operations need to keep up, particularly when hardware and software are procured from multiple vendors. Enterprise IT operations span on-premises, cloud, hybrid, and multi-cloud systems, often across multiple vendors. Applications also contain services, data stores, and connected devices that must work together. A guiding principle is to manage operations as code: define infrastructure, configuration, deployment, policies, and repeatable procedures in version-controlled form. Application architecture should support this approach through automated deployment, monitoring, and recovery.

Operations continue throughout a service's life. Teams provision and deploy resources, patch systems, manage configuration, monitor and alert on service health, test backups and disaster recovery, detect drift, and provide evidence for security and compliance audits. They must also respond to incidents and restore service within defined recovery objectives. These responsibilities call for continuous, proactive management.

Automation makes these activities consistent and repeatable. **Infrastructure as code** (**IaC**) provisions resources, deployment pipelines release applications, and automated checks identify drift and verify recovery procedures. This reduces human error, supports frequent changes that can be rolled back when needed, and records what changed and when. It also gives operations teams more time to improve service reliability.

Automation should be designed with safety controls. A script, runbook, or agent can quickly recover from a failed component, but it can also quickly repeat a bad action. Use approvals for high-risk operations, restrict automation permissions, keep every automated action auditable, and test automation in non-production environments before production use.

For your web-facing application, you can use machine-learning-based predictions to detect anomalies before they affect the system. You can raise an automated security ticket if someone exposes your server to the internet through HTTP port `80`. You can automate much of the infrastructure and redeploy it as a one-click solution. Automation also helps prevent human error, which can occur even when a person performs the same task repeatedly. Automation has become essential for IT operations.

For example, an enterprise may run a transaction system in its data center while deploying customer applications across multiple clouds. Version-controlled templates can provision servers, networks, and databases in each environment, while deployment pipelines release application changes. Automation can also patch systems, apply approved configuration changes, and check for drift. Monitoring can alert the operations team when CPU utilization, database connections, error rates, or response times breach defined thresholds. Security checks can flag an unintended internet-facing service before the change is deployed. Together, these workflows reduce human error, keep operations consistent across environments, and provide an audit trail of changes.

### Making incremental and reversible changes

**Operational optimization** is an ongoing process that requires continuous effort to identify gaps and improve on them. These gaps could be addressed by focusing on reliability, availability, performance, and cost-effectiveness, ensuring that the architecture supports the business goals and adapts to changing needs. Achieving operational excellence is a journey. Changes are always required in all parts of your workload to maintain it. For example, the operating systems on your server often need to be updated with a security patch provided by your vendor. Various software that your application uses needs version upgrades. You might need to make changes to the system to comply with new requirements.

You should design your workload so that all system components are updated regularly, ensuring the system benefits from the latest and most significant updates available. Automate your flow to apply small, incremental changes to avoid any significant impact. Any changes should be reversible to restore the system's working conditions in the event of issues. Incremental changes help with thorough testing and improve overall system reliability. Automate any change management to avoid human error and achieve efficiency.

For operational excellence, every change should have an owner, a rollback plan, observable success criteria, and a clear way to detect customer impact. This applies to application code, infrastructure templates, configuration, policies, prompts, model versions, and runbooks.

### Predicting failures and responding

Preventing failures is vital to achieving operational excellence. Failures are bound to happen, and it is critical to identify them as far in advance as possible. During architectural design, anticipate failure and design to prevent it. Assume that everything will fail all the time and have a backup plan ready. Perform regular exercises to identify any potential source of failure. Try to remove or mitigate any resource that could cause a failure during system operation.

Create a test scenario based on your **service-level agreement** (**SLA**) that includes a **recovery time objective** (**RTO**) and **recovery point objective** (**RPO**). Test the scenario and make sure you understand the impact of these objectives. Ensure your team is ready to respond to an incident by simulating a production-like scenario. Test your response procedure to confirm that it resolves issues effectively and builds a confident team familiar with its execution.

### Learning from mistakes and refining

As operational failures occur in your system, you should learn from the mistakes and identify the gaps involved. Make sure those same events do not occur again, and have a solution ready in case a failure occurs again.

One way to improve is by running a **root cause analysis** (**RCA**). During an RCA, you gather the team and ask five whys. Each why removes one layer of the problem until you reach its underlying cause. After identifying the cause, prepare a solution and update the operational runbook with the ready-to-use procedure.

As your workload evolves, you must ensure the operating procedure is updated accordingly. Make sure to validate and test all methods regularly and ensure that the team is familiar with the latest updates to execute them.

### Keeping the operational runbook updated

Often, a team overlooks documentation, which results in an outdated runbook. A **runbook** guides the execution of a set of actions to resolve issues arising from external or internal events. A lack of documentation can make your operations people-dependent, which can be risky given team attrition. Always establish processes to keep your system operations people-independent and document every aspect.

In the runbook, you want to track all previous events and actions taken by team members to resolve them, so that new team members can quickly resolve similar incidents during operational support.

The system admin should maintain the runbook with steps for starting, stopping, patching, and updating the system. The operations team should include the system testing and validation results, along with the procedure to respond to the event. Your runbook should also include the defined SLA for RTO/RPO, latency, scalability, performance, and so on.

Automate processes to annotate documents as a team applies changes to the system and also after every build. You can use annotations to automate your operations, and they are easily readable by code, enabling continuous alignment with business priorities and customer needs.

For GenAI and Agentic AI systems, runbooks should also describe model fallbacks, prompt or policy rollbacks, retrieval index refreshes, tool gateway failures, human approval escalations, and how to disable an agent safely. This prevents the operations team from treating AI components as a black box during incidents.

## Steps for operational excellence

The operations team needs to create procedures and steps to handle operational incidents and validate the effectiveness of their actions. They need to understand the business need to provide efficient support and collect systems and business metrics to measure the achievement of business outcomes.

The operational procedure can be categorized into three phases: planning, functioning, and improving. Let's explore technologies that can help in each phase.

### Planning for operational excellence

The first step in the operational excellence process is to define operational priorities to focus on high-business-impact areas. Those areas could include, for example, applying automation, streamlining monitoring, developing team skills as the workload evolves, and focusing on improving overall workload performance.

Tools and services are available that crawl your system, scanning logs and system activity. These tools provide a core set of assessments that suggest enhancements to the system's environment. They help set priorities by providing key insights and recommendations for optimization.

After identifying and understanding the priorities, you need to design the operation, including the workloads and the procedures to support them. The design of a workload should encompass its implementation, deployment, updating process, and operational strategy. An entire workload can be viewed as various application components, infrastructure components, security, data governance, and operations automation. After operational design, create a checklist for operational readiness. These checklists should be comprehensive to ensure the system is ready for operational support when it goes live in production. This includes the following:

- **Ownership and support**: Identify the service owner, support hours, on-call team, escalation path, and team support charter.
- **Monitoring and logging**: Confirm that dashboards, logs, and traces cover key transactions and are accessible to support staff.
- **Alerting**: Test alert thresholds, notifications, and routing to the correct team.
- **Incident communication**: Document who provides updates, which channels they use, and when stakeholders are notified.
- **Routine operations**: Test deployment, patching, configuration changes, and rollback procedures.
- **Capacity**: Validate scaling behavior and service quotas against expected peak demand.
- **Recovery**: Test backup restoration and record the achieved RTO and RPO.
- **Security and compliance**: Review access, secrets, open findings, and required audit evidence.
- **External support**: Document vendor contacts, support agreements, and escalation procedures.
- **Team readiness**: Train support staff, review runbooks, and complete the operational handoff.

For operational excellence planning, the following are the areas where you need appropriate tools for preparation:

- Capacity planning
- IT asset management
- Configuration management

Let's explore each area in more detail to understand the available tools and processes.

#### Capacity planning

**Capacity planning** helps you prepare the people, processes, and platforms required to operate a workload. It includes compute and storage capacity, as well as service quotas, observability ingestion limits, incident response coverage, on-call capacity, deployment windows, and support team readiness.

For example, an e-commerce application may need extra operational coverage during a seasonal sale. The architecture may scale automatically, but the operations plan should also confirm dashboard readiness, alert thresholds, escalation contacts, runbook accuracy, and the ability to handle more support tickets. Capacity planning is therefore both a technical and operational activity.

#### IT asset management

Operational excellence planning requires a list of IT inventory and tracking of its use. These inventories include infrastructure hardware, such as physical servers, network devices, storage, and end-user devices. You also need to keep track of software licenses, operational data, legal contracts, compliance, and so on. IT assets include any system, hardware, or information that a company uses to perform a business activity.

Keeping track of IT assets helps an organization make strategic and tactical decisions about operational support and planning. However, managing IT assets in a large organization can be daunting. Various **IT asset management** (**ITAM**) tools are available to support the process. Some popular ITAM tools are SolarWinds, Freshservice, ServiceDesk Plus, Asset Panda, PagerDuty, and Jira Service Desk.

IT management is more than tracking IT assets. It also involves monitoring and collecting asset data continuously to optimize usage and operation costs. ITAM makes the organization more agile by providing end-to-end visibility and the ability to apply patches and upgrades quickly. The following diagram illustrates ITAM:

![Figure 12.1 – ITAM process](assets/fig_12_01.png)

*Figure 12.1 – ITAM process*

As shown in the preceding diagram, the ITAM process includes the following phases:

- **Plan**: An asset lifecycle starts with planning, a more strategic focus to determine the need for overall IT assets and procurement methods. It includes a cost-benefit analysis and total cost of ownership.
- **Procure**: In the procurement phase, organizations acquire the asset based on the planning outcome. They may also decide to develop some holdings as required; for example, in-house software for logging and monitoring.
- **Integrate**: In this phase, an asset is installed in the IT ecosystem. The phase includes the operation and support of the asset, including defining user access; for example, installing a log agent to collect logs from all the servers in a centralized dashboard and restricting monitoring dashboard metrics to the IT operations team.
- **Maintain**: In the maintenance phase, the IT operations team keeps track of assets and acts to upgrade or migrate them based on the asset lifecycle; for example, applying a security patch provided by the software vendor. This involves tracking the end of life for licensed software, such as planning to migrate from Windows Server 2016 to Windows Server 2025 as the older operating system nears end of life.
- **Retire**: In the retirement phase, the operations team disposes of the end-of-life asset. For example, if an old database server is getting to the end of its life, then the team takes action to upgrade it and migrate the required users and support to the new server.

ITAM helps organizations adhere to **ISO 19770** compliance requirements. It includes software procurement, deployment, upgrade, and support. ITAM provides better data security and helps to improve software compliance. It also improves communication among business units, such as operations, finance, marketing, and frontline staff. Configuration management is another aspect of planning for operational excellence that helps to maintain IT inventory data along with details such as owner and current state. Let's learn more about it.

#### Configuration management

Configuration management maintains **configuration items** (**CIs**) to manage and deliver an IT service. CIs are tracked in the **configuration management database** (**CMDB**). The CMDB records whether a server is physical or virtual; its operating system and version, such as Windows 2022 or **Red Hat Enterprise Linux** (**RHEL**) 8.0; its owner, such as support, marketing, or HR; and its dependencies on other servers, such as order management.

Configuration management is different from asset management. Asset management handles the entire life cycle of an asset, from planning to retirement. At the same time, a CMDB is a component of asset management that stores configuration records for an individual asset. As shown in the following diagram, configuration management implements the integration and maintenance part of asset management:

![Figure 12.2 – IT asset life cycle versus configuration management](assets/fig_12_02.png)

*Figure 12.2 – IT asset life cycle versus configuration management*

Configuration management, as shown in the preceding diagram, implements the **Integrate** and **Maintain** part of asset management.

> **Note:** Configuration management and change management are complementary processes within IT operations. Configuration management focuses on maintaining an accurate and up-to-date record of all the components within an organization's IT environment, including their versions, configurations, and interrelationships. This ensures that systems are consistently and efficiently deployed and operated. On the other hand, change management oversees and controls modifications to the IT infrastructure, ensuring that changes are implemented in a coordinated, systematic manner to prevent unintended consequences. Together, they help maintain the integrity and stability of IT assets, with configuration management providing the detailed information necessary to assess the impact of changes and change management ensuring that alterations to configurations are properly planned, executed, and documented.

A configuration management tool can help the operations team reduce downtime by providing readily available information on asset configuration. The most popular configuration management tools are **Chef**, **Puppet**, **Ansible**, and **Bamboo**. You will learn more details about them in *Chapter 14*, *DevOps and Solution Architecture Framework*.

IT management becomes easier if your workload is in a public cloud such as AWS, Microsoft Azure, or GCP. Cloud vendors provide built-in tools to track and manage IT inventories and configurations in one place. For example, AWS Config tracks the resources created as part of an AWS workload, and AWS Trusted Advisor recommends cost, performance, and security improvements to help you manage the workload. The following screenshot shows an AWS Trusted Advisor example:

![Figure 12.3 – AWS Trusted Advisor dashboard](assets/fig_12_03.png)

*Figure 12.3 – AWS Trusted Advisor dashboard*

As shown in the preceding screenshot, the AWS **Trusted Advisor** dashboard shows 15 security issues that can be further explored to find out more details, among other things.

Configuration management plays a crucial role in continuously monitoring and documenting IT resource configurations, enabling the automation of configuration evaluations against predefined standards. The benefits of configuration management include:

- **Continuous monitoring**: It allows for the ongoing observation and documentation of changes in your IT resources' configurations.
- **Change management**: Helps track the interconnections between resources and review dependencies before implementing any changes.
- **Continuous assessment**: Facilitates regular audits and assessments to ensure that your IT resources comply with your organization's policies and guidelines.
- **Enterprise-wide compliance monitoring**: Offers a comprehensive view of compliance status across your enterprise, pinpointing any non-compliant accounts, and allows in-depth examination at the regional account level.
- **Management of third-party resources**: Enables the documentation of configurations for third-party resources, such as GitHub repositories, Microsoft Active Directory resources, and servers, whether on-premises or cloud-based.
- **Operational troubleshooting**: Captures a detailed history of configuration changes, aiding in the simplification of operational problem-solving.

Through configuration management, you can conduct security analyses, maintain continuous oversight of resource configurations, and assess them for potential security vulnerabilities. It is instrumental in ensuring compliance with internal policies and regulatory standards in your IT and third-party resources' configurations, and in continuously reviewing resource configuration changes against your desired standards.

In this section, you learned about asset management and configuration management. These are part of the **Information Technology Infrastructure Library** (**ITIL**) framework, which implements **Information Technology Service Management** (**ITSM**), relevant to operational excellence. ITSM helps organizations run their IT operations day to day. You can learn more about ITIL from its governing body, AXELOS, by visiting its website ([https://www.axelos.com/best-practice-solutions/itil](https://www.axelos.com/best-practice-solutions/itil)). AXELOS offers ITIL certification to develop skills in the IT service management process.

As you have learned about planning, let's now explore the functioning of IT operations in the next section.

### The functioning of operational excellence

Operational excellence is determined by proactive monitoring and quick response and recovery in the case of an unexpected event. By understanding the operational health of a workload, it is possible to identify when events and responses impact it. Use tools that help you understand the operational health of the system using **metrics** and **dashboards**. You should send log data to centralized storage and define metrics to establish a benchmark. These tools also enable the automation of responses to operational events, triggering their execution in response to specific alerts.

Modern operations also require observability. Monitoring tells you whether a known condition has crossed a threshold. Observability helps you investigate unknown behavior by correlating metrics, logs, traces, events, configuration changes, deployments, and business outcomes. As a solutions architect, you should design telemetry before production rather than adding it only after incidents.

> **Note:** Design workload components with a tested replacement or failover path. If a compute instance fails, launch a new virtual machine or container from a known-good image and route requests to it. If a network path or endpoint fails, redundant load balancers, gateways, and routes can move traffic to a healthy path. A database requires more care because it holds state: fail over to a replica or restore a backup, then validate the data before resuming service. Automate these recovery steps where practical, and retain logs and snapshots to investigate the failure after you restore service.

For the functioning of operational excellence, the following are the areas where appropriate tools are needed:

- Monitoring system health
- Handling alerts and incident response

Let's explore each area with information on the available tools and processes.

#### Monitoring system health

Keeping track of system health is essential to understanding *workload behavior*. The operations team uses system health monitoring to record any anomalies in system components and acts accordingly. Traditionally, monitoring is limited to the infrastructure layer, keeping track of the server's CPU and memory utilization. However, monitoring needs to be applied to every layer of the architecture. Significant components where monitoring is applied are:

- Infrastructure monitoring
- Application monitoring
- Platform monitoring
- Log monitoring
- Security monitoring

A useful operational dashboard should connect technical health to user and business outcomes. For example, instead of monitoring only CPU, you should also monitor successful checkout rate, payment authorization failures, queue age, order processing delay, and support ticket volume. These signals help the team understand whether the system is serving the business correctly.

These are discussed in the following subsections.

##### Infrastructure monitoring

Infrastructure monitoring is essential and is the most popular form of monitoring. Infrastructure includes the components required to host applications. These are core services such as storage, servers, network traffic, and so on.

Infrastructure monitoring may consist of metrics such as the following:

- **CPU usage**: Percentage of CPU utilized by the server in a given period.
- **Memory usage**: Percentage of RAM used by the server in a given period.
- **Network utilization**: Network packets *in and out* over the given period.
- **Disk utilization**: Disk read/write throughput and **input/output operations per second** (**IOPS**).

There are many more metrics available, and organizations need to customize their monitoring metrics to meet their application monitoring requirements. The following screenshot shows a sample monitoring dashboard for network traffic:

![Figure 12.4 – Infrastructure monitoring dashboard](assets/fig_12_04.png)

*Figure 12.4 – Infrastructure monitoring dashboard*

You can see on the preceding system dashboard that there is a spike on one day in the **Network In Average** pane, with color coding applied for different servers. The operations team can dive deep into this and the other graphs and resources to get a more granular view to determine the overall health of the infrastructure.

##### Application monitoring

Sometimes, your infrastructure is all healthy except for applications experiencing issues due to some bug in your code or problems with third-party software. You may have applied some vendor-provided operating system security patch that messed up your application. Application monitoring helps with this.

Application monitoring may include metrics such as the following:

- **Endpoint invocation**: Number of requests in a given period.
- **Response time**: Average response time to fulfill the request.
- **Throttle**: Number of valid requests rejected because the system lacks capacity to handle them.
- **Error**: Number of errors returned while the application responds to requests.

The following screenshot shows a sample application endpoint-monitoring dashboard:

![Figure 12.5 – Application monitoring dashboard](assets/fig_12_05.png)

*Figure 12.5 – Application monitoring dashboard*

Additional metrics depend on the application and technology. Examples include the amount of memory reclaimed during garbage collection in a Java application; the number of HTTP POST and GET requests to a RESTful service; and the number of 4XX client errors and 5XX server errors in a web application.

For distributed applications, include **distributed tracing** and **correlation identifiers** so that the operations team can follow one customer request across APIs, services, queues, databases, and third-party systems. Without traceability, incident response becomes slow because each team sees only its own component.

##### Platform monitoring

Your application may be utilizing several third-party platforms and tools that must be monitored. These may include the following:

- **Memory caching**: Redis and memcached.
- **Relational database**: Oracle Database, Microsoft SQL Server, **Amazon Relational Database Service** (**RDS**), PostgreSQL.
- **NoSQL database**: Amazon DynamoDB, Apache Cassandra, MongoDB.
- **Big data platform**: Apache Hadoop, Apache Spark, Apache Hive, Apache Impala, Amazon **Elastic MapReduce** (**EMR**).
- **Containers**: Docker, Kubernetes, OpenShift.
- **Business intelligence tools**: Tableau, MicroStrategy, Power BI, Amazon QuickSight.
- **Messaging system**: MQSeries, **Java Message Service** (**JMS**), RabbitMQ, **Simple Queue Service** (**SQS**).
- **Search**: OpenSearch, Solr search-based application.

Each of the tools mentioned above has its own set of metrics you need to monitor to ensure your application is healthy overall. The following screenshot shows the monitoring dashboard of a relational database platform:

![Figure 12.6 – Platform monitoring dashboard for a relational database management system (RDBMS)](assets/fig_12_06.png)

*Figure 12.6 – Platform monitoring dashboard for a relational database management system (RDBMS)*

In the preceding dashboard, you can see that the database has lots of writing activity, showing that the application is continuously writing data. On the other hand, read events are relatively consistent except for some spikes.

##### Log monitoring

Traditionally, log monitoring was a manual process, and organizations took a reactive approach to analyze logs when issues were encountered. However, with more competition and increasing user expectations, it has become essential to take quick action before users notice any issues. For a proactive approach, you should have the ability to stream logs in a centralized place and run queries to monitor and identify issues. For example, if some product page throws an error, you need to know the error immediately and fix the problem before the user complains; otherwise, you will suffer a revenue loss.

In the event of a network attack, you need to analyze your network logs and block suspicious IP addresses. Those IPs may send an erroneous number of data packets to bring down your application. For a web-facing application, investigate unusual traffic using evidence from the appropriate network and security services. Amazon VPC Flow Logs record network-flow metadata, AWS WAF logs web requests, and Amazon GuardDuty identifies suspicious activity. Centralize these logs and findings and alert the security team when traffic patterns or threat detections require investigation. AWS Shield helps mitigate DDoS attacks, while AWS WAF can filter or rate-limit malicious HTTP(S) requests. Security groups and network ACLs restrict traffic to resources and subnets; they are access controls rather than monitoring tools. Block specific IP addresses when the evidence supports it, but do not rely on IP blocking alone because an attack may come from many sources.

Monitoring systems such as AWS CloudWatch, Logstash, Splunk, and Google Stackdriver provide agents to install on your application server. The agent will stream logs to a centralized storage location. You can directly query central log storage and set up alerts for any anomalies.

The following screenshot shows a sample network log collected in a centralized place:

![Figure 12.7 – Raw network log streamed in a centralized data store](assets/fig_12_07.png)

*Figure 12.7 – Raw network log streamed in a centralized data store*

You can run a query in these logs and find out the top 10 source IP addresses with the highest number of reject requests, as shown in the following screenshot:

![Figure 12.8 – Insight from a raw network log query](assets/fig_12_08.png)

*Figure 12.8 – Insight from a raw network log query*

As shown in the preceding query editor, you can create a graph and set an alarm if the number of rejections detected crosses a certain threshold, such as more than 5,000.

##### Security monitoring

Security is a critical aspect of any application. Security monitoring should be considered during solution design. As you learned when you looked at security in the various architectural components in *Chapter 10*, *Security Considerations*, security needs to be applied at all layers. It would be advisable to implement security monitoring to act and respond to any adverse event.

The following list shows where security monitoring needs to be applied:

- **Network security**: Monitor any unauthorized port opening, suspicious IP addresses, and activity.
- **User access**: Monitor any unauthorized user access and suspicious user activity.
- **Application security**: Monitor any malware or virus attack.
- **Web security**: Monitor for **Distributed Denial of Service** (**DDoS**) attacks, SQL injection, or **cross-site scripting** (**XSS**).
- **Server security**: Monitor any gaps in security patches.
- **Compliance**: Monitor any compliance lapses such as violations of **payment card industry** (**PCI**) compliance checks for payment applications or the **Health Insurance Portability and Accountability Act** (**HIPAA**) for healthcare applications.
- **Data security**: Monitor unauthorized data access, data masking, and data encryption at rest and in transit.

The following screenshot shows an example of usage monitoring with Amazon GuardDuty in AWS:

![Figure 12.9 – Usage monitoring using Amazon GuardDuty](assets/fig_12_09.png)

*Figure 12.9 – Usage monitoring using Amazon GuardDuty*

Other tools that can be used for security monitoring include Imperva, McAfee, Qualys, Palo Alto Networks, Sophos, and Symantec.

While you are putting application monitoring tools in place, it is also essential to monitor the monitoring system itself. Make sure to monitor the host that runs it. For example, if the monitoring tool is hosted on Amazon EC2, AWS CloudWatch can monitor the health of the EC2 instance.

#### Handling alerts and incident response

Monitoring is one part of operational excellence; the other is handling alerts and acting on them. Alerts define the thresholds that require action. For example, if server CPU utilization reaches 70 percent for 5 minutes, the monitoring tool can record high utilization and alert the operations team before the system crashes. The team can add a server manually, or an autoscaling policy can add capacity based on demand and notify the team.

Alert design should reduce noise. Too many low-quality alerts create *alert fatigue*, while missing alerts delay response. Define alerts from customer impact, service-level objectives, and clear operator action. If an alert does not require an action, consider turning it into a dashboard signal or report instead of waking up the team.

Incident response is essential for dealing with these alerts and resolving issues. Actions taken can be automated or managed by an operations team to address system outages or failures. This process ensures that any disruptions are promptly and efficiently handled, reducing their impact on the organization's operations and maintaining the system's reliability and availability for users and stakeholders.

Define alert categories and prepare the response according to severity. The following levels show one way to categorize alert priority:

- **Severity 1**: This is a critical-priority issue. A `Sev1` issue should only be raised when there is a significant customer impact for which immediate human intervention is needed. A `Sev1` alert could be that the entire application is down. The typical team needs to respond to these alerts within 15 minutes and requires 24/7 support to fix the issue.
- **Severity 2**: This is a high-priority alert that should be addressed during business hours. For example, the application is up, but the rating and review system is not working for a specific product category. The typical team needs to respond to these alerts within 24 hours and requires regular office-hours support to fix the issue.
- **Severity 3**: This is a medium-priority alert that can be addressed during business hours over days, for example, the server disk is going to fill up in 2 days. The typical team needs to respond to these kinds of alerts within 72 hours and requires regular office-hours support to fix the issue.
- **Severity 4**: This is a low-priority alert that can be addressed during business hours within a week. For example, a **Secure Sockets Layer** (**SSL**) certificate may expire in 2 weeks. The typical team responds to these alerts within a week using regular office-hours support.
- **Severity 5**: This falls into the notification category, where no escalation is needed, and it can be simple information, for example, sending a notification that deployment is complete. Here, no response is required in return since it is only for information purposes.

Each organization can have different alert severity levels according to its application needs. Some organizations may want to set four severity levels, while others may go for six. Also, alert response times may differ. Some organizations may want to address `Sev2` alerts within 6 hours on a 24/7 basis rather than waiting for them to be addressed during office hours.

When setting up an alert, make sure the title and summary are concise and descriptive. An alert is often sent to a mobile device by SMS or to a pager, so it must provide enough information for the recipient to act immediately. Include the relevant metric data in the message body. For example, write "The disk is 90% full on the `production-web-1` server" instead of "The disk is full." The following screenshot from CloudWatch shows an example alarm dashboard:

![Figure 12.10 – Alarm dashboard](assets/fig_12_10.png)

*Figure 12.10 – Alarm dashboard*

As shown in the preceding alarm dashboard, one alarm is in progress because a NoSQL Amazon DynamoDB table called `testretail` is using a low write capacity unit, resulting in unnecessary additional costs.

The bottom alarms and the top two alarms have an `OK` status because the data collected during monitoring is well within the threshold.

> **Note:** There may sometimes be alarms showing insufficient data, which means more data points are needed to determine the state of the resources you monitor. Consider this alarm valid if data can be collected to move it into the OK state.

Testing incident response for critical alerts is important to ensure that you can respond according to the defined SLA. Set the threshold correctly so that the team has enough time to act without receiving excessive alerts. After the issue is resolved, confirm that the alert resets to its original state and is ready to capture new event data.

An incident is any unplanned disruption that negatively affects the system and its customers. The first response is to recover the system and restore the customer experience; the underlying issue can be addressed after service is restored. Automated alerts help detect incidents quickly and minimize user impact. They can also trigger failover to a disaster recovery site if the entire system is unavailable while the primary system is repaired.

For example, AWS uses AWS **Fault Injection Service** (**FIS**) in game days to test systems and train on-call engineers. An experiment can stop a selected server or simulate an Availability Zone interruption. The team then measures whether the application continues to meet its availability and response-time targets, whether traffic moves to healthy capacity, and how quickly operators respond. Defined targets and CloudWatch alarm stop conditions limit the experiment's scope and duration. These tests reveal gaps in both the architecture and its recovery procedures. For more information, refer to [https://aws.amazon.com/blogs/mt/learn-from-aws-fault-injection-service-team-approach-to-game-days/](https://aws.amazon.com/blogs/mt/learn-from-aws-fault-injection-service-team-approach-to-game-days/).

Monitoring, alerts, and incident response are critical components of achieving operational excellence. All monitoring systems typically have an alert feature integrated with them. A fully automated alert and monitoring system improves the operations team's ability to maintain system health and provide expertise, enabling quick action and a better user experience.

As you monitor your application environment, it is crucial to apply continuous improvement and continuously strive to achieve excellence. Let's learn more about improving operational excellence.

### Improving operational excellence

Continuous improvement is required for any process, product, or application to excel. Operational excellence requires continuous improvement to mature over time. You should record all lessons learned and update remedies in your operations runbook. For operational improvement, the following are the areas where you need appropriate tools:

- **IT operations analytics** (**ITOA**)
- RCA
- Auditing and reporting

#### IT operations analytics

ITOA is the practice of gathering data from various sources to make decisions and predict potential issues you may encounter. It is essential to analyze all events and operational activities to improve. Analyzing failures will help to predict any future event and keep the team prepared to provide the appropriate response.

A large organization could have hundreds of systems generating a massive amount of data. Implement a mechanism to collect logs of operational events, activities across workloads, and infrastructure changes, and store this data for a defined period, such as 90 or 180 days. ITOA uses big data architecture to store and analyze multiple terabytes of data from all over the place.

It helps you discover issues you could not find by looking at individual tools and helps you determine dependencies between various systems, providing a holistic view.

As shown in the following diagram, each system has its own monitoring tool that helps provide insights and maintain individual system components. For operations analytics, you need to ingest this data in a centralized place. Having all operational data collection in one place gives you a single source of truth, where you can query required data and run analytics to get meaningful insights:

![Figure 12.11 – Big data approach for ITOA](assets/fig_12_11.png)

*Figure 12.11 – Big data approach for ITOA*

To create an operations analytics system, you can use scalable big data storage such as Amazon S3. You can also store data in an on-premises Hadoop cluster. For data extraction, an agent such as the Amazon CloudWatch agent can be installed on each server and send monitoring data to a centralized storage system. Third-party tools such as ExtraHop and Splunk can help extract data from various systems.

Once data is collected in centralized storage, you can perform *data transformation* to convert the data, making it ready for search and analysis. Data transformation and cleaning can be achieved using big data applications such as Spark, MapReduce, AWS Glue, and so on.

To visualize the data, you can use a business intelligence tool such as Tableau, MicroStrategy, or Amazon QuickSight. This approach builds an **extract, transform, and load** (**ETL**) pipeline. You will learn more in *Chapter 15*, *Data Engineering for Solution Architecture*.

You can further apply machine learning, generative AI, and operational analytics to detect unusual patterns, summarize incidents, identify likely causes, and recommend next actions. As you learned in *Chapter 2*, AI can help operations teams work faster, but runbooks, approvals, and human accountability should still govern the recommendations.

#### Root cause analysis

For continuous improvement, you want to prevent any errors from happening again. If you can identify problems correctly, an efficient solution can be developed and applied. It is essential to get to the root cause of the problem to fix it.

Five whys is a simple technique for identifying the root cause of a problem. The team reviews an event and asks five consecutive questions to uncover the underlying issue. For example, suppose data should appear in an application monitoring dashboard but does not. You can ask five whys to identify the root cause.

**Problem**: The application dashboard is not showing any data.

- Why: Because the application is unable to connect with the database.
- Why: Because the application is getting a database connectivity error.
- Why: Because the network firewall is not configured for the database port.
- Why: Because the configured port is a manual check, and the infrastructure team missed it.
- Why: Because the team lacks tools for automation.

The five whys reveal a manual configuration error during infrastructure creation as the root cause. Automating infrastructure creation can help prevent similar incidents. Although the problem initially appears to affect only the application, the analysis identifies a broader process issue.

RCA helps the team document lessons learned and build on them for operational excellence. Update and maintain the runbook as code, and share best practices across the team.

#### Auditing and reporting

Auditing helps identify malicious activity caused by internal or external interference and supports recommendations for resolving it. An audit is especially important when an application must comply with regulatory requirements such as PCI, HIPAA, FedRAMP, or ISO. Many regulatory frameworks require organizations to conduct regular audits, verify system activity, prepare compliance reports, and maintain certifications.

An audit is essential to prevent and detect security events. A hacker may silently get into your system and systematically steal information without anyone noticing. Regular security audits can uncover a hidden threat.

Consider conducting a regular audit for cost optimization to identify if resources are running idle when not required. Also, determine resource demand and available capacity so that you can plan.

An IT audit ensures you safeguard IT assets and licenses, protect data integrity, and maintain adequate operations to achieve your organizational goals.

The preceding screenshot illustrates a data audit stored in an Amazon S3 bucket using Amazon Macie. Amazon Macie is a data security and privacy service powered by machine learning and pattern-matching technologies. It is specifically designed to detect and safeguard sensitive data within AWS environments.

![Figure 12.12 – Data audit report summary from Amazon Macie](assets/fig_12_12.png)

*Figure 12.12 – Data audit report summary from Amazon Macie*

The data audit report in the preceding screenshot shows data accessibility, encryption, and data-sharing reports along with data storage and size details.

Auditing steps include planning, preparing, evaluating, and reporting. Any risk items must be highlighted in the report, and follow-ups should be conducted to address open issues.

## Driving operational excellence for agentic AI applications

As you design Agentic AI applications, operational excellence becomes more than monitoring infrastructure health. You need to understand whether the agent completed the business task correctly, used trusted context, followed policy, called the right tools, and escalated when it could not act safely. This is different from a traditional application where the logic path is usually fixed. In an Agentic AI system, the workflow may include planning, retrieval, model calls, tool execution, approval, and learning from feedback.

The following diagram shows a practical operating model for Agentic AI applications. It connects the user request to the agent workflow, runtime, action layer, and business outcome. It also shows the supporting services you need for observability, evaluation, knowledge, memory, governance, incident review, and continuous improvement.

![Figure 12.13 – Operational excellence architecture for agentic AI applications](assets/fig_12_13.png)

*Figure 12.13 – Operational excellence architecture for agentic AI applications*

In this architecture, the user request may come from a chat interface, portal, API, or business event. The agent workflow creates the plan, tracks state, applies policy, and routes work. The agent runtime calls the foundation model, retrieval service, memory store, and approved tools. The action layer may create a ticket, run a runbook, request approval, notify a team, or call an enterprise API. The outcome may be a resolved task, an escalation, or a documented recommendation.

The key point is that every step should be observable and governed. Observability captures metrics, logs, traces, prompts, retrieval results, tool calls, and approvals. Evaluation checks whether the agent followed policy, used evidence, and produced a useful outcome. Knowledge and memory provide runbooks, policies, service history, task state, and summaries. Governance applies identity, access control, risk tiers, audit logs, retention rules, and ownership. When something fails, the incident review and change pipeline help you improve prompts, policies, tools, retrieval indexes, model choices, and workflow logic.

### Understanding operational excellence in agentic AI systems

Agentic AI systems introduce a new operational model because the application can plan steps, retrieve context, call tools, update workflow state, and ask for human approval. This means the operations team must *monitor the complete task*, not only the model endpoint. A model call may succeed, but the workflow can still fail if retrieval returns stale content, a tool call times out, memory is unavailable, or an approval task is not completed.

For example, an enterprise IT support agent may receive a user request, retrieve an approved runbook, check identity group membership, open a ticket, and recommend an access workflow. Operational excellence requires the team to know which step failed, who owns the action, what evidence was used, and whether the user received a correct outcome.

You should treat the agent as a production workflow, not as a chatbot experiment. The system needs ownership, runbooks, dashboards, alerts, escalation paths, release controls, and post-incident learning. If an agent can change business state, such as creating refunds, approving access, updating tickets, or triggering remediation, then operations teams need the same level of control they expect from other production automation.

### Designing observable and measurable agent workflows

You should design telemetry for each agent step. Capture the user goal, workflow identifier, model request, retrieval query, source documents, tool call, approval status, error, retry, fallback action, and outcome. This trace should not expose sensitive data unnecessarily, but it should give the operations team enough evidence to troubleshoot and improve the workflow.

Useful operational metrics include task success rate, escalation rate, tool failure rate, retrieval failure rate, approval delay, model timeout rate, retry count, task completion time, and percentage of responses supported by approved evidence. For Agentic AI, a dashboard that only shows token usage and model latency is incomplete. You need to see whether the agent completed the business task correctly.

For example, in a customer support workflow, you should know how many refund requests were resolved automatically, how many were routed to a supervisor, how many failed because the order API was unavailable, and how many responses were missing policy evidence. These metrics help you improve the workflow instead of only tuning the model prompt.

### Automation, monitoring, and continuous improvement

Agent automation should be treated like production automation. Start with read-only actions, then introduce controlled state-changing actions only when the process is observable, reversible, or approval-gated. Use tool allowlists, idempotency keys, timeouts, retry limits, and runbook-based actions. If the agent cannot complete a task safely, it should escalate rather than invent a result.

Continuous improvement should include prompt versions, policy versions, retrieval index quality, tool schemas, model versions, and evaluation results. When you change a prompt, model, tool, or retrieval source, you should test common scenarios again. A small change in any of these components can change the operational behavior of the agent.

**Artificial intelligence for IT operations** (**AIOps**) can support this operating model by correlating events across applications, infrastructure, tools, model calls, retrieval systems, and workflow state. For example, if an incident agent starts escalating more tickets after a model update, AIOps can help connect that change to model latency, retrieval failures, or policy-check errors. The goal is not to let AIOps make every decision automatically. The goal is to help operations teams detect patterns faster and improve the system with evidence.

### Incident management and root cause analysis for agentic workflows

When an Agentic AI incident occurs, the RCA should look beyond the model answer. Review the retrieved evidence, memory state, tool call payload, approval decision, policy check, prompt version, model version, and workflow transition. The root cause may be a stale document, missing permission filter, broken tool adapter, changed API schema, or incomplete runbook rather than the foundation model itself.

For example, if a customer support agent incorrectly routes a refund case, the team should determine whether the return policy was outdated, the order status API returned inconsistent data, the risk tool timed out, or the approval workflow was skipped. This gives the team a practical improvement path instead of simply blaming the AI response.

A good RCA should also identify whether the failure was preventable through better validation, better retrieval quality, stronger tool contracts, clearer escalation rules, or improved evaluation tests. This helps you convert incidents into architecture improvements.

### Change management and deployment practices

Operational change management for Agentic AI should cover prompts, policies, tools, retrieval content, model selection, memory rules, and workflow definitions. These artifacts should be versioned and deployed through controlled pipelines. Rollback should be possible when a new policy, prompt, model, or tool schema creates unexpected behavior.

A good release process includes scenario tests, adversarial tests, schema validation, retrieval quality checks, and human review for high-risk workflows. In production, monitor drift in escalation rate, task completion rate, user feedback, policy violations, and manual override rate after each release.

For example, if you update the return policy for an e-commerce support agent, you should test common cases such as late delivery, damaged item, missing package, high-value order, and repeat refund request. This confirms that the agent still follows policy and routes exceptions correctly.

### Building a culture of learning and optimization

Agentic AI operations should improve through regular review. Operations, security, product, data, and architecture teams should review failed tasks, near misses, user feedback, and high-cost workflows. The goal is to improve the runbook, evidence quality, tool design, and workflow control, not only to tune the prompt.

As a solutions architect, you should ensure that Agentic AI systems are owned and operated like other production systems. Define an owner, support model, escalation path, operational dashboard, evaluation suite, change process, and retirement plan. This helps prevent unmanaged agents from becoming another hidden operational risk.

Operational excellence for Agentic AI comes from closing the loop between workflow execution and learning. When the system captures what happened, why it happened, and how the outcome was handled, teams can improve the architecture over time. This is how you move Agentic AI from a proof of concept to a reliable enterprise capability.

## Achieving operational excellence in the public cloud

A public cloud provider such as AWS, GCP, or Azure provides many built-in capabilities and guidance to achieve operational excellence in the cloud; for example, cloud providers advocate automation, one of the most essential factors for operational excellence.

Taking the example of the AWS cloud, the following services and practices can help with operational excellence. The exact service choices will vary by organization. Still, the architecture goal is the same: plan the workload, operate it with clear telemetry and automation, and continuously improve it from operational evidence.

- **Planning phase:** The following AWS services help you in the planning phase:
  - **AWS Trusted Advisor and AWS Well-Architected Tool**: These services can help review workloads against cloud best practices and identify operational, security, reliability, performance, and cost improvement opportunities.
  - **Infrastructure as code**: AWS CloudFormation, **AWS Cloud Development Kit** (**AWS CDK**), Terraform, or similar tools help define infrastructure, policy, governance, and operational configuration as repeatable code.
  - **AWS Systems Manager**: AWS Systems Manager helps manage servers and cloud resources at scale for patching, inventory, automation, session access, running commands, and operational tasks.
- **Functioning phase:** The following AWS services help you with the functioning phase:
  - **Amazon CloudWatch**: CloudWatch provides metrics, logs, alarms, dashboards, events, and application observability capabilities that help teams detect and investigate operational issues.
  - **AWS Lambda and workflow automation**: Lambda, workflow services, and event-driven automation can help respond to operational events, enrich alerts, open tickets, or start approved remediation steps.
- **Improving phase:** The following AWS services will help you with the improving phase:
  - **Amazon OpenSearch Service and log analytics**: Search and analytics tools can help analyze operational logs, correlate events, and support incident investigation.
  - **Source repositories and knowledge bases**: Store runbooks, scripts, infrastructure templates, prompt versions, policy files, and operational documentation in controlled repositories such as GitHub, GitLab, AWS CodeCommit where already used, or an enterprise knowledge platform.

AWS provides various capabilities to provision your applications and infrastructure as code. These capabilities help you to automate operations and incident response. With AWS, you can easily replace failed components with a good version and analyze the failed resources without impacting the production environment.

On AWS, you can collect and combine logs from system operations, workload activities, and infrastructure to create a comprehensive history of activities, a task effectively accomplished using services such as AWS CloudTrail and AWS CloudWatch. Utilizing AWS tools, you can then query and analyze these operational logs over time using tools such as Logs Insights and Athena. This analysis can help you identify areas for improvement and enhance your system's efficiency and security. In the cloud, resource discovery is easy, as all assets are located under the API and web-based interfaces within the same hierarchy. You can also monitor your on-premises workload from the cloud. For security auditing in the AWS cloud, Amazon GuardDuty and Amazon Detective provide excellent insight and details across multiple accounts.

Operational excellence requires an ongoing commitment. Each operational failure should be thoroughly analyzed to enhance the performance and reliability of your application. This process involves understanding the specific demands and characteristics of your application's load and adapting your operational strategies accordingly. Further, by documenting regular activities as a runbook, following steps to guide issue handling, using automation, and creating awareness, your operations will be ready to deal with any failure event.

## Driving efficiency with CloudOps

**CloudOps** refers to processes, tools, and best practices for efficiently operating and managing cloud environments. Benefits of CloudOps include improved efficiency, reduced costs, better security and compliance, faster recovery from failures, and the ability to scale rapidly.

For modern enterprises, CloudOps also needs to cover cloud-native services, SaaS integrations, data pipelines, AI workloads, and Agentic AI workflows. The operating model should define who owns each service, how changes are approved, how incidents are handled, and how operational data is reviewed for improvement.

The key pillars of CloudOps, applicable across cloud providers, are:

- **Set up governance**: Implement a secure, well-architected environment. Utilize tools such as AWS Organizations, Azure Management Groups, or Google Cloud Resource Manager for account organization and governance. Enforce policies with tools such as AWS Control Tower or Google Cloud's Policy Intelligence.
- **Enable compliance**: Continuously monitor configurations with tools such as AWS Config, Azure Policy, or Google Cloud Security Command Center. Automate compliance checks and remediation to align with industry standards.
- **Provision and orchestrate**: Accelerate environment setup using infrastructure-as-code with tools such as AWS CloudFormation, Azure Resource Manager templates, or Google Infrastructure Manager. Employ tools such as AWS Service Catalog, Azure Service Catalog, or Google Cloud Service Catalog to manage standardized IT service portfolios.
- **Monitor and observe**: Ensure observability using tools such as AWS CloudWatch, Azure Monitor, or Google Cloud Operations Suite. Quickly identify and troubleshoot issues to maintain system performance and reliability.
- **Centralize operations**: Manage your infrastructure at scale using tools such as AWS Systems Manager, Azure Automation, or Google Cloud Operations for automation and centralized management, enhancing operational efficiency.
- **Manage costs**: Control and optimize expenses with tools such as AWS Cost Explorer, Azure Cost Management, or Google Cloud Cost Management. Set budgets, monitor spending, and detect anomalies to keep costs in check.

By aligning CloudOps practices, you can maintain a consistent and efficient operational framework, regardless of the cloud environment.

Automation is the backbone of CloudOps. It helps organizations manage complex cloud environments more efficiently and with fewer errors. For example, infrastructure changes, which can be error-prone if done manually, are automated through AWS CloudFormation or a similar tool, ensuring consistency and speed. When performance issues are detected by monitoring tools such as AWS CloudWatch, automated actions can be triggered to address these issues without manual intervention.

Adopting CloudOps starts with foundational governance and compliance. For example, a digital marketing agency may begin by securing its cloud environment in line with best practices before fully automating its deployment pipelines. As the agency grows, cross-team collaboration becomes important for sharing practices and tools. By starting with governance and compliance and gradually adding automation, teams can manage costs and scale operations effectively.

> **Note:** Although these examples use AWS, the same concepts apply to other public clouds, including GCP and Azure.

With CloudOps, the entire lifecycle of building, deploying, monitoring, and operating cloud environments is streamlined, paving the way for agile development and operational excellence.

To learn more about CloudOps, you can refer to our other book, *AWS for Solutions Architects*.

## Building AIOps for agentic AI application operations

AIOps uses data, analytics, automation, and AI-assisted reasoning to improve how teams monitor, detect, investigate, and respond to operational events. CloudOps covers deploying, monitoring, securing, and recovering cloud workloads. AIOps adds AI capabilities by correlating signals, detecting anomalies, identifying likely causes, and recommending responses. For example, if application latency rises after a deployment, AIOps can connect the alert with the change and database metrics to help the team investigate. An agentic AI workflow can take this further by gathering evidence, running approved diagnostics, and proposing or carrying out a controlled remediation. CloudOps remains the operational foundation; AIOps helps teams interpret signals and act on them.

AIOps does not replace operations teams. It helps them work faster and with better context. Instead of asking engineers to manually inspect many dashboards and log streams during an incident, an AIOps capability can correlate alerts, group related events, identify likely causes, summarize recent changes, and recommend the next action. The operations team still owns the decision, especially when the action affects production systems or customers.

For example, in an e-commerce platform, a sudden checkout failure may trigger alerts from the web layer, payment service, database, queue, and customer support system. Without AIOps, each team may investigate its own dashboard separately. With AIOps, the platform can correlate the events, detect that the issue started after a payment API deployment, summarize the likely impact, and recommend a rollback or traffic shift based on the runbook. In the following diagram, the most important design idea is that AIOps depends on good telemetry. If you do not collect reliable metrics, logs, traces, events, deployment history, and business signals, the AIOps layer will only automate incomplete analysis. The quality of the recommendation depends on the quality, freshness, and structure of operational data.

![Figure 12.14 – AIOps for agentic AI applications](assets/fig_12_14.png)

*Figure 12.14 – AIOps for agentic AI applications*

The preceding diagram shows how AIOps helps operations teams manage modern cloud and Agentic AI applications. Telemetry sources such as applications, infrastructure, cloud services, agents, and tools send operational data into an observability pipeline. This pipeline collects metrics, logs, traces, events, and workflow state. For Agentic AI systems, it also captures model health, retrieval quality, tool calls, workflow state, and human feedback.

AIOps analytics then uses this operational data to correlate events, detect anomalies, classify incidents, and predict business impact. For example, if a checkout service slows down, AIOps can connect application latency, database errors, recent deployment events, and infrastructure metrics to identify the likely cause faster. After analysis, the system supports action and response. It may create an incident ticket, run an approved runbook, request human approval, or notify the right team. The final learning loop helps improve operations over time through root cause analysis, runbook updates, threshold tuning, and policy improvement.

For agentic AI applications, this flow is important because failures may not only come from servers or APIs. They may also come from poor retrieval results, model latency, failed tool calls, repeated agent steps, or missing human approval. AIOps helps you observe the full workflow, not just the infrastructure underneath it.

Agentic AI applications make AIOps more important because they introduce new operational signals. You need to monitor model health, retrieval quality, memory behavior, tool calls, workflow state, approval delays, escalation rate, and human feedback. A model endpoint may be healthy, but the business task may still fail because retrieval returned stale content, a tool adapter changed, or an approval workflow stalled.

For example, consider an enterprise IT support agent that helps users resolve access issues. The agent may retrieve an access policy, check identity group membership, open a ticket, and recommend an approval workflow. If the agent starts creating duplicate tickets or routing too many cases to human support, AIOps can help correlate the issue with a recent tool schema change, a policy update, or a retrieval index refresh. This allows the operations team to fix the root cause instead of only treating each failed request as a separate incident.

### Design considerations for AIOps

As a solutions architect, you should design AIOps as an operational capability, not as a separate black-box. It should fit the way your organization manages incidents, changes, alerts, runbooks, service ownership, and post-incident reviews. Its value comes from helping teams detect issues earlier, understand impact faster, reduce noise, and take the right next action with sufficient evidence. Consider the following areas:

- **Telemetry quality and context**: AIOps depends on the signals you provide. If logs are incomplete, metrics are inconsistent, traces are missing, or events lack service ownership and environment details, the AIOps output will be weak. You should define which signals are collected from applications, infrastructure, cloud services, security tools, data platforms, and Agentic AI workflows. For Agentic AI applications, this should also include model latency, retrieval quality, tool-call status, workflow state, approval delays, escalation rate, and user feedback. Good telemetry provides AIOps with the context it needs to correlate symptoms across the entire system.
- **Data retention, access, and privacy**: You should define rules for operational data retention, access, and privacy. AIOps platforms may process logs, traces, prompts, tickets, chat transcripts, and diagnostic data. Some of this data may contain sensitive customer, employee, or business information. As an architect, you need to decide how long data is retained, who can access it, whether sensitive fields should be masked or tokenized, and how operational data is protected across environments. This is especially important when operational signals include Agentic AI prompts, retrieved documents, tool outputs, or human approval comments.
- **Service ownership and escalation**: AIOps can identify patterns, but teams still need to know who owns the service, who should respond, and which runbook applies. Each alert, anomaly, or recommendation should be linked to a service catalog, an owner, a severity level, and an escalation path. For example, if an e-commerce checkout service is failing, AIOps should help determine whether the issue lies with the payment service team, inventory service team, database team, network team, or a third-party provider. Without clear ownership, AIOps may create useful insights but still fail to drive action.
- **Start with practical use cases**: Begin with practical use cases before moving to advanced automation. Good early use cases include:
  - Alert correlation
  - Anomaly detection
  - Incident summarization
  - Probable cause analysis
  - Noise reduction
  - Runbook recommendation
  - Change-impact analysis

These use cases help operations teams gain trust because they support human decision-making without immediately changing production systems. For example, during an incident, AIOps can group related alerts, summarize recent deployment changes, identify the most likely affected service, and recommend the first runbook to check.

- **Controlled remediation**: As the organization matures, you can introduce controlled remediation for low-risk actions. These actions may include restarting a non-production job, scaling a read replica, clearing a temporary queue backlog, or opening a ticket with prefilled evidence. For high-risk actions, such as changing production network rules, issuing refunds, disabling user access, restarting critical systems, or modifying data, AIOps should recommend and prepare evidence while a human or governed workflow approves the action. This keeps automation useful without removing accountability.
- **Feedback and continuous improvement**: You should design feedback loops from the beginning. AIOps should learn from incident outcomes, false positives, suppressed alerts, missed incidents, manual overrides, and post-incident reviews. If AIOps suppresses an alert incorrectly, recommends the wrong action, or misses a recurring pattern, the team should treat that as an operational improvement opportunity. Update rules, models, thresholds, runbooks, data sources, and ownership metadata based on lessons learned. This keeps AIOps aligned with real production behavior rather than becoming another tool that teams stop trusting.
- **Change management**: AIOps also needs change management. Every change to alert rules, correlation logic, automation policies, runbooks, or model configuration should be tested and reviewed. If you introduce a new deployment pipeline, database platform, Agentic AI workflow, or monitoring source, update the AIOps configuration so it understands the new signal path. Otherwise, the platform may continue using old assumptions and produce incomplete recommendations.

For Agentic AI operations, AIOps should help teams monitor the complete workflow, not only th infrastructure. It should help identify whether failures are coming from model timeouts, poor retrieval quality, unavailable memory services, tool-call errors, approval delays, repeated agent loops, or policy violations. For example, if an IT support agent suddenly escalates more requests than usual, AIOps should help correlate that behavior with a new prompt version, a broken identity API, a stale runbook index, or a model routing issue.

As you design AIOps, keep the operating model clear. AIOps should assist operations teams, not hide complexity from them. Teams should be able to inspect why a recommendation was made, what evidence was used, and what action was taken. This transparency is important for trust, auditability, and continuous improvement. A well-designed AIOps capability helps your organization move from reactive operations to evidence-driven operations, while still keeping humans accountable for high-impact decisions.

## Summary

Operational excellence can be achieved by continuously improving according to operational needs and lessons learned from past events. You can achieve business success by increasing the excellence of your operations. Focus on developing and managing applications in a way that boosts efficiency and ensures highly responsive deployments. Implementing best practices in your workloads is key to achieving operational excellence.

In this chapter, you learned about design principles for operational excellence. These principles include operational automation, continuous improvement, incremental changes, failure prediction, and response readiness.

You learned about various phases of operational excellence and corresponding technology choices. In the planning phase, you learned about ITAM to track the inventory of IT resources and identify dependencies between them using configuration management.

You learned about alerts and monitoring in the functioning phase of operational excellence, and you considered various kinds of monitoring, including infrastructure, application, log, security, and platform monitoring. You learned about the importance of alerts and how to define alert severity and respond to it.

During the improvement phase, you learned about IT operations analytics, building a big data pipeline for analytics, performing RCA with the five whys, and using audits to detect malicious activity and unnoticed threats.

You learned about operational excellence in the cloud and different built-in tools that can be utilized for operational excellence in the AWS cloud. Finally, you learned about CloudOps and how it can help you to streamline cloud operations.

You also learned how operational excellence applies to GenAI and Agentic AI systems. These systems require observable workflows, governed automation, versioned prompts and policies, monitored tool calls, reliable escalation, and evidence-based post-incident learning. Finally, you learned how AIOps can correlate operational signals, support incident analysis, and recommend governed actions.

You have now learned best practices for performance, security, reliability, and operational excellence. In the next chapter, you will learn about cost-optimization practices, including how architecture decisions influence cloud, operating, and AI workload costs.

