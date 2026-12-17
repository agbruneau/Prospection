# Chapter 13: Cost Considerations

In the previous chapter, you learned about operational excellence and the use of automation to optimize post-production operations, resulting in reduced human error, increased efficiency, and, ultimately, cost savings. Optimizing the cost of your architecture is vital to maintaining an efficient and sustainable IT environment. This involves understanding and managing the resources your applications consume, ensuring you pay only for what you need. In this chapter, we will explore various strategies for cost optimization, including right-sizing resources, selecting appropriate pricing models, and utilizing budgeting and cost management tools.

One of the primary goals of any business is to increase profitability while serving customers. Cost is a crucial topic of discussion when a project is initiated. Application upgrades and the addition of new product features depend heavily on the available funding. The product's costs are everyone's responsibility and must be considered at every stage of the product lifecycle (from planning to post-production). This chapter will help you understand the best practices for optimizing costs for your IT solutions and operations.

**Cost optimization** is a continuous process that requires careful management without sacrificing customer experience. Cost optimization does not mean cost reduction, but it reduces business risk by maximizing **return on investment** (**ROI**). You will need to understand your customers' needs before planning any cost-optimization strategies and acting accordingly. Often, if customers are looking for quality, they are willing to pay a higher price.

In this chapter, you will learn about design principles for optimizing the cost of your solution. The cost aspect needs to be considered for every phase and component of the architecture. You will understand how to select the right technology to optimize costs at every layer. You will learn about the following cost-optimization practices in this chapter:

- Design principles for cost optimization
- Understanding techniques for cost optimization
- Cost optimization for generative AI and Agentic AI workloads
- Driving cost optimization in the public cloud
- Green IT and its influence on cost considerations

By the end of this chapter, you will understand techniques for optimizing costs without compromising business agility or outcomes. You will also understand how to monitor costs and apply governance for cost control. First things first, let's start with the design principles for cost optimization, which lay the foundation for a cost-aware architecture.

## Design principles for cost optimization

Cost optimization includes increasing business value, minimizing risk, and reducing business costs. Plan your application costs by estimating the budget and forecasting expenditure. To realize cost savings, implement a cost-optimization plan and closely monitor your expenditure.

Several principles can help you achieve cost optimization; common design principles for this are covered in the following sections. You will find that all cost-optimization design principles are closely related and complementary. Let's have a look at these.

### Calculating the total cost of ownership

Often, organizations overlook the **total cost of ownership** (**TCO**) and base decisions on the upfront cost of acquiring software and services, known as **capital expenditure** (**CapEx**). While determining the upfront cost is essential, TCO matters most in the long run. The TCO includes both CapEx and **operational expenditure** (**OpEx**), covering all the dimensions of the application lifecycle. CapEx is the cost organizations pay upfront to acquire services and software. OpEx includes the costs of operation, maintenance, training, and retirement of software applications. Consider both CapEx and OpEx to make more strategic decisions and calculate your ROI over the long run.

For example, when you buy a refrigerator that runs 24/7, you look for an energy-efficiency rating to keep your electricity bill low. You are ready to pay a higher upfront price because you know the total cost over time will be lower due to savings on your energy bill. Now, let's take the example of a data center. There is an upfront hardware acquisition cost involved (CapEx). However, the data center setup incurs additional ongoing costs (OpEx), including heating, cooling, rack maintenance, infrastructure administration, security, and so on.

For a typical use case, when you are purchasing and implementing software, consider the following costs to calculate the TCO:

![Figure 13.1 – TCO for an IT application](assets/fig_13_01.png)

*Figure 13.1 – TCO for an IT application*

> **Note:** Off-the-shelf software refers to pre-built, mass-produced applications that are designed to cater to a wide audience with similar needs, as opposed to custom software that is tailored to meet the specific requirements of a particular business or user.

Let's look at this at a more granular level. Each TCO component has the following common costs involved for off-the-shelf software, such as Oracle or an MS SQL database:

- **Purchase and setup costs**: These are the upfront costs of acquiring the software and the services required to deploy it. These include the following:
  - Software cost includes the software purchase price with user licenses.
  - Hardware costs include purchasing a server and storage to deploy the software.
  - Implementation costs consist of the time and effort to get the software ready for production.
  - Migration costs include moving data to the new system.
- **Operational and maintenance costs**: These are the continuous costs to keep the software running for the business use case, including the following:
  - Software maintenance and support
  - Patching and updates, which software vendors often release to fix any potential bugs
  - Custom enhancements to fit software to your organization's needs
  - Data center costs to maintain the hardware server
  - Security
  - License renewals
- **Human resources and training costs**: These are overhead costs for training staff to use the software to support business activities. These costs include the following:
  - Application admin staff
  - IT support staff
  - Functional and technical consultants
  - Training and training tools

To optimize costs, start with business fit and strategic value rather than user count alone. A SaaS product such as Salesforce CRM may meet the need without your organization owning the application. If you need a tailored application, PaaS lets your team build it while the provider manages much of the platform. IaaS can host purchased or custom software when you need more control over its operating environment, but it also brings more responsibility for maintenance and security. Build and own a capability when available products cannot meet critical requirements or when it creates meaningful differentiation. Compare the TCO of each option, including subscriptions, implementation, integration, operations, support, upgrades, and exit costs. Then use budgets and forecasts to assess whether the chosen approach delivers the expected ROI.

For an agentic AI application, TCO extends beyond application code and cloud infrastructure. Include model inference, embeddings, vector storage, retrieval, memory, orchestration, tool calls, evaluations, monitoring, security controls, human review, and ongoing prompt, policy, and model maintenance. Managed services such as Amazon Bedrock AgentCore can reduce the effort of building and operating the agent runtime, memory, tool gateway, identity, and evaluation capabilities through usage-based pricing. Their charges, along with model and external service costs, still belong in the TCO calculation.

For example, a customer support refund agent may appear inexpensive if you count only model tokens. Its full cost also includes order API calls, fraud checks, approval workflows, audit storage, and support team review of exceptions. Compare the cost per completed refund case, including escalations, to determine whether the managed approach delivers savings.

### Planning the budget and forecast

Every business needs to plan its expenditures and calculate ROI. Budget planning gives guidance to organizations and teams on cost control. Organizations plan long-term budgets for 1 to 5 years, which help them run the business based on the funding required. This budget then comes down to the individual projects and applications. During solution design and development, the team needs to consider the available budget and plan accordingly. The budget helps to quantify what the business wants to achieve. The forecast provides an estimate of the company's performance.

Budget planning is an important strategic planning tool in the long run, and the forecast provides a more tactical estimate to determine the business direction. In application development and operation, without a budget and a forecast, you can quickly lose track and overrun estimated costs. These two terms may be confusing, so let's understand the difference between a budget and a forecast:

| **Aspect** | **Budget** | **Forecast** |
| --- | --- | --- |
| Definition | A detailed financial plan outlining expected revenues, expenses, and resource allocations for a specific period. | An updated projection of a company's financial performance based on current trends and near-term expectations. |
| Time frame | Typically set for a longer term, such as annually. | More dynamic; updated regularly (monthly or quarterly). |
| Frequency of adjustment | Adjusted infrequently, maybe once a year or during significant changes. | Updated regularly based on actual business progress and near-term outlook. |
| Purpose | Used to guide business decisions, strategic planning, and resource allocation. | Used to make informed operational decisions and adjustments based on recent trends and predictions. |
| Performance evaluation | Used to determine performance by comparing planned versus actual costs and revenues. | Not typically used for performance evaluation against goals but for understanding potential future financial positions. |
| Examples | Deciding on organization restructuring, planning annual marketing spend, and setting annual sales targets. | Adjusting staffing levels, modifying marketing strategies based on recent performance, and updating revenue expectations. |

*Table 13.1 – Budget versus forecast*

Forecasts help you take immediate action, whereas a budget may become unachievable as market conditions change. As shown in the following diagram, forecasts based on historical expenditure can prompt you to adjust costs for the following month:

![Figure 13.2 – Forecast report](assets/fig_13_02.png)

*Figure 13.2 – Forecast report*

The preceding cost and usage forecast report shows historical costs from January through July 2026 and a forecast for August 2026. The 80 percent prediction interval helps you compare expected spending with your monthly budget and take action before the billing period closes.

For an agentic AI application, budget planning should be based on expected task volume and cost per completed task, not only infrastructure capacity. You should forecast the expected numbers of user requests, agent steps, model calls, retrieval calls, tool calls, retries, evaluations, and human approvals during normal and peak periods. For example, during a retail sale event, a support agent may receive many more refund, delivery, and product questions, so the budget forecast should include higher inference usage, vector search load, tool API usage, and escalation capacity.

Next, let's look at how managing demand and services can improve cost efficiency.

### Managing demand and service catalogs

Almost every organization has a centralized IT team that works with internal business partners such as application development and support teams of various business units. The IT team manages demand for IT infrastructure, including the costs of all software and hardware, and the support required to manage application hosting. Business partners often need a greater understanding of the cost drivers for their IT services. For example, application development teams tend to overprovision their development or test environments, resulting in additional costs.

You can get demand forecasts from various organizational units in advance, which can help you better align IT infrastructure supply across the organization. By consolidating all requirements in one place, an organization can benefit from economies of scale. You might achieve lower variable costs because a large contract can yield greater economies of scale. Aggregating requirements from all organizational units can result in lower prices.

Enterprises using AWS, Google Cloud, or Azure may negotiate private pricing based on expected spend. They can also reduce costs for predictable workloads through AWS Reserved Instances or Savings Plans, Azure Reservations, and Google Cloud committed use discounts. For example, if 20 application servers run year-round, the organization could cover its stable baseline with a commitment and pay on demand for seasonal increases. Interruptible batch jobs or test workloads may use lower-priced Spot Instances or Spot VMs, provided they can restart when the provider reclaims capacity. Review actual usage before committing, because paying for unused capacity can erase the expected savings. These agreements are especially beneficial for organizations that commit to larger workloads by consolidating their resources within a single cloud provider. By committing to a certain level of usage or spending, companies can negotiate lower prices, translating into significant cost savings.

Organizations can take one of the following two approaches to manage demand and services:

- **Demand management**: To save costs in your existing IT environments (where you may observe overspending), you can adopt a **demand-led approach**. It will help improve cost efficiency in the short term as you introduce a few new services. You can analyze historical data to understand the factors driving demand and identify cases of overprovisioning. Establish a process between the IT team and business partners to streamline IT service operational costs.
- **Service catalog management**: If there is a demand for new services and you do not have much historical data, you can take the **service-led approach**. In this approach, you need to understand the demand for the most frequently used services and create a catalog. For example, suppose the development team asks for a Linux server with a MySQL database to create a development environment. In that case, the IT team can create a service catalog to help the dev team provision a small Linux server and a database server. Similarly, the IT team can identify the most common set of services and attach a granular cost.

Each approach can generate significant cost savings in the short and long term. However, these transformations present substantial challenges, as you need to change the project planning and approval process. The business and finance teams need to align and understand the clear relationship between business growth and increased IT capacity. The cost model needs to be built around the most efficient approach by combining cloud, on-premises, and off-the-shelf offerings.

For an Agentic AI application, demand management should define which agent capabilities are available to which users, teams, tenants, or business units. A service catalog can describe approved agents, supported workflows, allowed tools, model choices, risk tiers, token quotas, and approval requirements. This helps prevent uncontrolled usage where teams create many agents that call expensive models or tools without ownership, budget limits, or clear business value.

### Keeping track of expenditure

FinOps makes technology costs visible and assigns them to the teams responsible for them. Establish a consistent cost-allocation strategy using accounts or subscriptions, resource tags or labels, and rules for shared services. For example, record the application, environment, cost center, and owner so monthly reports can show the cost of a system, department, or project. Combine cost data with business outcomes when assessing ROI; expenditure alone does not establish the return.

Cost optimization is a shared responsibility, and you need to have a mechanism to hold everyone accountable. Often, organizations introduce a **show-back** or **charge-back** mechanism to share cost responsibility between organizational units. Showback reports each team's costs for visibility without charging its budget. Chargeback assigns those costs to the team's budget through the organization's financial process. Both require allocation rules that owners understand and apply consistently.

The centralized billing account informs each organizational unit of its expenditure in the show-back approach but does not charge the actual amount. Each business unit within an organization manages its budget under a master payee account in the charge-back approach.

The master account charges the business units back for their monthly IT resource consumption. These approaches make each organizational unit more cost-aware and responsible for its expenditures.

When implementing cost control for your organization, it is better to start with show-back as a stepping stone and move to charge-back as the organizational model matures.

For each business unit, you should create expenditure awareness by configuring notifications so that teams receive alerts as they approach the forecasted or budgeted consumption amount. Create a mechanism to monitor and control your costs by appropriately assigning them to the right business initiative. Provide visibility to create accountability for costs by team. Cost tracking will help you understand team operations.

Each workload is different; use the pricing model that best suits your workload to minimize costs. Establish mechanisms to ensure business objectives are achieved by applying cost-optimization best practices. You can avoid overspending by defining a *tagging strategy* that links business units to specific expenditures and by using a **check-and-balance** approach.

For an Agentic AI application, expenditure tracking should connect usage to the business workflow. You should tag or attribute cost by agent, workflow, tenant, business unit, model, tool, and environment so that teams can understand cost per resolved case, cost per generated recommendation, cost per incident investigation, or cost per approval workflow. This level of visibility helps you identify whether cost growth is coming from user adoption, inefficient prompts, large context windows, repeated retries, weak retrieval, or expensive tool calls.

### Continuous cost optimization

If you follow cost-optimization best practices, you should be able to compare current costs with historical activity. It is always possible to reduce the cost of migrated and mature applications over time. Cost optimization should continue until the cost of identifying savings exceeds the amount you expect to save. Until that point, continually monitor spending and look for new ways to reduce costs, such as removing idle resources. For instance, consider a company that uses cloud services across development, testing, and production environments. By monitoring its cloud expenditure, the company identifies several development instances that remain underutilized or idle, especially during off-peak hours. It then schedules these instances to shut down when they are not in use, such as at night and on weekends. The company pays for the resources only while they are active, reducing cloud spending and freeing budget for other work.

Cost optimization should run as a feedback loop. Compare spending and utilization with historical activity and budgets, detect waste, apply approved changes, and measure whether costs fall without harming service objectives. Continue while the expected savings justify the effort and risk of making changes.

For a balanced architecture in terms of cost and performance, ensure that the resources you pay for are well utilized and that IT resources, such as server instances, are not significantly underutilized.

Utilization metrics can be misleading when they reflect exceptionally high- or low-cost periods. Evaluating them without context can lead to skewed interpretations and decisions. For instance, basing infrastructure provisioning on data from peak periods, such as Black Friday, for an e-commerce site can result in significant overprovisioning. During less busy periods, resources may be substantially underutilized. Analyze metrics in context so that resources align with typical demand rather than only peak or atypical usage. This approach prevents unnecessary expenditure and supports effective cost management.

Application-level metrics for cost optimization need to be considered carefully. For example, introduce archival policies to control data storage capacity. To optimize the database, you should assess appropriate database deployment needs, such as whether multi-location deployments are essential or whether provisioned IOPS are appropriate for your database utilization. You can use the SaaS model to help your employees focus on applications and business activities, reducing your administrative and operational overhead.

To identify gaps and implement necessary changes to save costs, you should implement resource management and change control processes throughout the project lifecycle. The aim is to help your organization design the architecture as optimally and cost-effectively as possible. Keep looking for new services and features that directly reduce your costs.

In this section, you explored design principles for cost optimization, from budget planning to proactive monitoring and continuous improvement. These principles help align architecture decisions with performance, operational, and financial goals.

For an Agentic AI application, continuous cost optimization should be part of the release and operations process. Each change to a prompt, model, retrieval index, memory rule, tool schema, or workflow can change cost behavior. You should regularly review cost per task, token usage, cache hit rate, retrieval efficiency, tool-call volume, escalation rate, and evaluation cost, then tune the architecture without reducing answer quality, safety, or compliance.

Let's now look at techniques that can help you reduce costs and increase ROI.

## Understanding techniques for cost optimization

Enterprises are investing more in technology to gain a competitive edge and keep up with rapid growth. With economic instability, cost optimization becomes an essential but challenging task. Companies spend a lot of time researching and reducing costs across procurement, operations, and vendor management. Many companies even share data centers, call centers, and workspaces as a cost-saving method. Sometimes, organizations delay upgrades to avoid buying new, expensive hardware.

An organization can save more by looking into its IT architecture across the organization. Improving the existing architecture can open doors to new opportunities and business for the company, even if it requires a slight adjustment to the budget. Let's identify focus areas where companies can save money and increase revenue through techniques such as moving to the cloud, simplifying their architecture, virtualizing resources, and sharing resources.

### Reducing architectural complexity

Organizations often need a centralized IT architecture, yet business units end up building their own toolsets. Lack of overall control leads to many duplicate systems and data inconsistencies. IT initiatives within individual business units are driven by short-term goals.

In such cases, business units need to be better aligned with the organization's long-term vision, such as the organization's digital transformation. Furthermore, it adds complexity to maintaining and upgrading those systems. A simple step to define standards and avoid duplication can help save costs.

The following diagram shows a complex architecture on the left-hand side, where business units work in their own applications without standardization, leading to duplicate applications with many dependencies. This kind of architecture results in high costs and risks. Any new experiment takes a long time to reach the market, resulting in a loss of competitive edge. Process standardization, the development of reusable architecture patterns, and the establishment of a suite of shared services collectively provide a comprehensive and flexible framework that supports an agile environment. By applying automation within this framework, organizations can streamline operations, avoid redundant efforts, and significantly reduce costs. This holistic approach not only enhances operational efficiency but also boosts ROI, demonstrating strategic alignment between architectural practices and business objectives for optimal financial performance.

![Figure 13.3 – Architectural standardization](assets/fig_13_03.png)

*Figure 13.3 – Architectural standardization*

The first step is to eliminate duplication and identify functional reuse across the business unit to reduce architectural complexity. Incorporating all these reusable components across the organization into a service catalog can significantly enhance accessibility and efficiency. A service catalog acts as a centralized repository where teams can find and leverage predefined architecture patterns, services, and resources. During the gap analysis of existing architecture, you may find code, existing components, and projects that can be reused across the organization to support your business requirements. To reduce the complexity of your IT architecture, consider an out-of-the-box solution that fits your business needs and delivers ROI. Customization should be your last approach if no other option is available.

Any new application needs an accessible integration mechanism to interact with the existing system via a RESTful architecture. Harmonizing the UI design across the application provides a set of standard UI packages that can be reused for any new application.

Similarly, other modules can be reutilized with service-oriented design. You learned about RESTful patterns in *Chapter 6*, *Solution Architecture Design Patterns*; these help you keep the different pieces of software working independently while still communicating with each other to build an entire system.

In the modular approach, each team is responsible for developing a service that all teams across the organization can use, avoiding duplication. As an architect, you should help the team create a service-oriented design in which each team handles individual architectural components as services that can be developed independently. With a microservices architecture, you can deploy an entire application in a modular way. If one component is not working, you can rework it without impacting the whole application. For example, a payment service designed to collect payments from customers visiting an e-commerce website can also be used to pay vendors in the vendor management system.

Once you set up a centralized IT architecture, a modular approach helps keep costs down. Empowering your IT architecture team can help align organizational units with the company's vision and support other parallel projects to follow the overall strategy. It also helps to provide consistency in other critical services that are often overlooked, such as legal, accounting, and human resources.

With the help of the IT architecture team, you can receive valuable feedback and ensure projects align with business needs and requirements. By overseeing the overall architecture across teams, an architect can advise on whether any duplicate effort, project, process, or system needs to be aligned with business needs. The centralized architecture will reduce complexity and tech debt, increase stability, and improve quality.

For an Agentic AI application, architectural complexity directly affects cost because each additional planner, evaluator, agent, memory store, retrieval path, or tool gateway adds model calls, infrastructure, monitoring, and testing effort. You should start with the simplest pattern that satisfies the business need, such as a retrieval-grounded assistant or a single agent with approved tools, before moving to multi-agent orchestration. Complexity is justified only when it improves task success, governance, or productivity enough to offset the additional operating cost.

The overall idea of centralized architecture is to increase IT efficiency, so let's learn more about that.

### Increasing IT efficiency

Nowadays, every company uses and consumes IT resources. Having too many servers, laptops, and software licenses, and maintaining high storage capacity, consumes a lot of funding. Licenses are among the resources that are sometimes underused, undiscovered, idle, or improperly installed, and they consume significant funding. A centralized IT team can lead the effort to optimize license usage by tracking used software licenses and retiring unused ones. The team can save costs by negotiating a bulk discount with the vendor.

To increase IT efficiency, cancel non-compliant projects that consume additional funding and resources. You should also help teams revisit their support strategy and terminate unused or misaligned projects.

The following methods can be considered for cost optimization:

- Re-evaluate high-cost projects, as they may need to be better aligned with the business vision. Reshape projects with high value but no direct impact on the IT strategy.
- Deprioritize projects with little to no business value, even if aligned with the IT strategy.
- Cancel non-compliant projects with low business value.
- Decommission or retire unused applications.
- Replace legacy systems with modern ones to reduce maintenance costs.
- Avoid duplicate projects by reutilizing existing applications.
- Wherever possible, consolidate data and develop an integrated data model. You will learn about maintaining a centralized data lake in *Chapter 15*, *Data Engineering for Solution Architecture*.
- Consolidate vendor procurement across the organization to save IT support and maintenance costs.
- Consolidate systems that perform the same function, such as payment or access management.
- Eliminate costly, wasteful, overprovisioned projects and expenditures.

Moving to the cloud can be an excellent way to scale IT resources efficiently and reduce costs. Public cloud providers, such as AWS, offer a *pay-as-you-go* model, so you pay only for what you use. For example, an On-Demand Amazon EC2 instance used as a development desktop can be configured with Instance Scheduler on AWS to stop outside working hours. Running it for 50 hours instead of 168 hours per week reduces billed compute hours by about 70 percent. Attached storage continues to incur charges while the instance is stopped, so savings on the complete desktop will be lower. Refer to EC2 stop and start costs here: [https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/how-ec2-instance-stop-start-works.html](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/how-ec2-instance-stop-start-works.html).

The batch processing system needs to be spun up only to process jobs and can be shut down immediately afterward. It works just like any electrical appliance: you switch it off when not in use to save on electricity costs.

Applying automation is an effective way to increase overall IT efficiency. Automation helps eliminate costly human labor and reduces the time spent on routine tasks, thereby reducing errors. Automate things wherever possible to provision servers, run monitoring jobs, and process data.

Consider the trade-offs when optimizing costs. Let's take an example. If you go to a theme park where you want to go on lots of good rides, you are willing to pay a higher price to see the value of your spending. To attract more customers, if the vendor decides to reduce prices and adjust by lowering the number of enjoyable rides, you may go to another theme park, as you are looking for a good time. Here, competitors will gain an edge and attract existing customers, while the current vendor will lose business. In this case, cost reduction adds business risk, which is not the right cost-optimization approach.

Your goal should be measurable, and the measures should focus on both business output and your system's cost. Quantitative measures help you understand the impact of increasing output and reducing costs. The organizational and team-level goals must align with the application's end users. At the organizational level, the goals will span business units. At the team level, they will be more aligned with individual systems. For example, you can set up a goal at the business unit level to reduce the cost per transaction by 10% every quarter or 15% every six months. Defining goals ensures that systems improve over their lifetime.

For an Agentic AI application, IT efficiency comes from automating repetitive work while keeping high-risk actions under control. A well-designed agent can summarize tickets, retrieve runbooks, prepare change requests, draft customer responses, or classify incidents so that teams spend less time on manual investigation. However, efficiency should be measured by business outcome, such as faster resolution, fewer manual handoffs, lower cost per ticket, or reduced operational backlog, not only by the number of model responses generated.

Let's look at how we can apply standardization and governance.

### Applying standardization and governance

Organizations need a strategy to analyze misalignment and overconsumption, reduce complexity, define guidelines for the appropriate and efficient use of systems, and implement processes where required. Creating and implementing these guidelines will help companies develop a standardized infrastructure and reduce duplication and complexity.

To implement governance, you must set up resource limits across the organization. Putting the service catalog in place using **Infrastructure as Code** (**IaC**) helps ensure teams are not overprovisioned beyond their allocated capacity. You should have a mechanism to understand and act on business requirements quickly. Consider resource creation and decommissioning when applying resource limits and defining the process to change them.

> **Note:** With IaC, the entire infrastructure setup from networks and servers to databases and application services can be defined in code files using languages such as YAML or JSON. These files can then be version-controlled, allowing teams to track changes over time, roll back to previous configurations, and apply the same configurations across different environments, ensuring consistency and reducing configuration drift. Popular tools such as Terraform, AWS CloudFormation, and Ansible enable IaC, allowing teams to define IaC and apply these definitions to create or change infrastructure.

Businesses operate multiple applications by various teams. These teams can belong to different business units within their revenue stream. Attributing resource costs to an application, business unit, or team drives efficient usage behavior and helps reduce costs. You can define resource capacity based on cost attribution and on the requirements of the group, organizational unit, or department. You can use resource tagging and account structuring to organize costs.

As shown in the following screenshot, you can organize your accounts into different **organizational units** (**OUs**), such as HR and Finance, and each department within an OU can have its own accounts. For example, here, **HR** has separate accounts for **Payroll** and **Marketing**, while **Finance** has individual accounts for **Sales** and **Marketing**:

![Figure 13.4 – Enterprise account structure for OUs](assets/fig_13_04.png)

*Figure 13.4 – Enterprise account structure for OUs*

You can control costs at each business unit and department level in the preceding account-structuring strategy. Adopting a charge-back mechanism for each department increases accountability for costs at a more granular level, helping optimize costs.

Account structuring helps you to apply high security and compliance standards across the organization. Because each account is linked to a parent account, you can significantly reduce vendor resource use by consolidating expenditures across the organization.

### Resource cost tagging

Cloud providers let you tag resources such as virtual machines, storage, and databases with an application, owner, cost center, and environment. Define these as required fields and apply them during provisioning so teams can allocate costs, manage inventory, automate operations, and support access and compliance controls.

On AWS, tag policies standardize tag names and values, AWS Config can detect missing required tags on supported resources, and IAM or service control policies can prevent some resources from being created without them. Activate cost-allocation tags in **Billing** so they appear in cost reports. For on-premises assets, record equivalent ownership information in an asset inventory or **configuration management database** (**CMDB**); a hostname alone does not identify who owns the cost.

As shown in the following screenshot, to get complete cost visibility and consolidation across resources, you can tag each resource provisioned at the team level, which provides more granular control:

![Figure 13.5 – Resource tagging for cost visibility](assets/fig_13_05.png)

*Figure 13.5 – Resource tagging for cost visibility*

In the preceding diagram, you can see the tagging strategy, which indicates that the server in question is for application deployment and is used by the development team. The **Marketing** department of the **Finance** business unit owns this server. In this way, the organization can gain granular visibility into cost expenditures, and the team will be more frugal in their spending. However, you can adopt the show-back mechanism at the team level and charge-back mechanisms at the department and business unit levels.

You can define your tagging mechanism to attach a name-value pair, such as resource name and owner name, to any resource. The following screenshot shows the costs sorted by the `aws:createdBy` tag, which helps determine the cost of each resource that is auto-created by AWS:

![Figure 13.6 – Resource expenditure dashboard for a cost tag](assets/fig_13_06.png)

*Figure 13.6 – Resource expenditure dashboard for a cost tag*

Business leaders should evaluate the overall requirements for an efficient IT architecture. Functional teams need to collaborate on the architecture and define governance that establishes accountability. Establish standards for architecture reviews, create a baseline for new project initiatives, document the compliance process, and identify a route for improvement.

Engage all impacted stakeholders within your business in usage and cost discussions. The CFO and application owners must understand resource consumption and purchasing options. Department owners must understand the overall business model and the monthly billing process. This will help set the direction for the business units and the company as a whole.

Make sure third-party vendors are aligned with your financial goals and can adjust their engagement models. Vendors should provide a cost analysis of any application they own and develop. Each team within the organization should be able to translate management's business, cost, and usage factors into system adjustments, helping the application implement and achieve the company's desired goals.

For an Agentic AI application, standardization helps control cost across teams. You should define approved model tiers, prompt templates, tool schemas, retrieval patterns, evaluation tests, tagging rules, budget limits, and approval workflows. Without standardization, each team may build its own agent stack, duplicate tools, use larger models than needed, and create unmanaged cost exposure.

### Monitoring cost usage and reports

Continuous cost optimization starts with consistent cost-allocation tags that are activated for billing reports, so teams can attribute spending to products and departments. In AWS, Cost Explorer shows historical trends and forecasts, while AWS Budgets alerts owners when actual or forecast costs cross agreed thresholds. For more detailed analysis, teams can query the AWS Cost and Usage Report with Amazon Athena and present the results in Amazon QuickSight dashboards. AWS Cost Anomaly Detection adds alerts for unusual spending. Review these dashboards alongside resource utilization, act on waste or unexpected growth, and measure whether each change delivers the expected savings. The following are the primary areas where you should have data visualizations for cost savings:

- Determine the most significant investments in resources.
- Analyze and understand your expenditure and usage data.
- Budget and forecast.
- Receive an alert when you exceed your budgeted or forecasted thresholds.

The following report shows AWS resource expenditure by service from January 2026 to July 2026, with August 2026 shown as a forecast. The visualization helps you compare service-level cost patterns across Audit Manager, CloudTrail, API Gateway, EC2 Instances, Amazon Bedrock, Security Hub, and other services. In this example, the "Others" category and Audit Manager show consistently high monthly spend, while EC2 Instances and Amazon Bedrock also contribute to recurring cost. As a solutions architect, you can use this type of report to identify which services need deeper analysis, right-sizing, cleanup, or usage governance. The August forecast helps the business unit act before costs are fully incurred, rather than waiting until the bill is finalized.

![Figure 13.7 – Resource cost and usage report by service](assets/fig_13_07.png)

*Figure 13.7 – Resource cost and usage report by service*

The preceding report helps business owners understand historical cost patterns, but it supports a reactive approach to cost control. Hidden costs can therefore go undetected for a period. By adding a forecast, business owners can take a proactive approach and make decisions in advance.

The following report shows monthly cost expenditure in the filled bars and forecast spending in the empty bars with estimated ranges. Looking at the report, you can see that it is likely that costs may increase in the next couple of months, and you can take action to understand cost attributes and control costs:

![Figure 13.8 – Cost trend and cost forecast report](assets/fig_13_08.png)

*Figure 13.8 – Cost trend and cost forecast report*

Monitoring your costs against the budget can provide another proactive measure to control them. Setting up an alert when expenditure reaches a certain proportion of the budget (50% or 80%) helps you review and adjust your ongoing costs.

In the following report, you can visually compare monthly cost patterns and identify whether current spending is moving toward or away from the expected budget range. Based on the following report, IT admins could take action to optimize costs and bring them within the monthly budget.

![Figure 13.9 – Cost and budget report](assets/fig_13_09.png)

*Figure 13.9 – Cost and budget report*

Cost and budget reports help you to control costs by taking proactive action. Combining your actual running costs with budgets and forecasts provides effective daily cost control.

You can also set up an alert when your actual cost reaches a certain threshold in the budget or forecast, which notifies you via email or **SMS** and prompts you to take action to control costs.

The following screenshot shows an alert configured for estimated costs above $500. You can configure multiple alerts, for example, at $300 and $400 of the estimated charge:

![Figure 13.10 – Alert based on actual cost](assets/fig_13_10.png)

*Figure 13.10 – Alert based on actual cost*

One way to control costs is to right-size your environment by monitoring resources and triggering alarms for over- or underutilization. Use monitoring tools such as Splunk or CloudWatch, together with custom logs, to evaluate metrics such as application memory utilization. Low resource utilization can indicate an opportunity to optimize costs. For example, you can analyze CPU utilization, RAM utilization, network bandwidth, and the number of application connections.

You must be careful when resizing your environment to ensure you are not affecting the customer experience. The following are best practices to apply when you perform right-sizing:

- Make sure monitoring reflects the end-user experience. Measure response times over a representative period and report the 99th-percentile (p99) latency: the time within which 99% of requests complete. This reveals slow requests that an average response time may hide.
- Select the correct monitoring cycle, such as every hour, day, or week. For example, if you conduct daily analyses, you might miss a weekly or monthly cycle of high utilization and underprovision your system as a result.
- Assess the cost of change against the cost savings. For example, you may need to perform additional testing or engage additional resources to resize. This cost-benefit analysis will help you assign resources.
- Identify application utilization against your business requirement. For example, look at how many user requests are expected to come by the end of the month or during the peak season. Identifying and optimizing utilization gaps allows you to reduce costs. To do this, use the right tool that covers all dimensions, from cost-saving to system utilization and the impact on customer experience due to changes, and then utilize reports to understand the business ROI impact due to cost changes.

You have to be very diligent when using cloud resources, as every second counts toward your costs, and overlooking cost optimization and monitoring can be costly. Let's learn more about cost optimization in the public cloud.

## Cost optimization for Agentic AI applications

As you learned in the chapters on Agentic AI architecture principles and application design patterns, an Agentic AI application is not only a model call. It can include a user experience layer, a workflow engine, an agent runtime, a retrieval system, a memory store, a tool gateway, an evaluation service, an approval process, and an observability pipeline. Each component can incur costs. As a solutions architect, you need to optimize the total cost of the task, not just the cost of the foundation model request.

For example, a customer support refund agent may retrieve policy documents, inspect order history, call a shipment API, check for fraud signals, request approval, generate a customer response, and log evidence. The model token cost is only one part of the expense. Retrieval, vector storage, API calls, retries, evaluation runs, human review, and workflow execution also contribute to the total cost. This is why Agentic AI cost optimization should focus on **cost per successful business task**.

The following diagram illustrates the key cost-control points in an Agentic AI workflow. You should apply the cost policy before the agent starts work, measure cost drivers during execution, and use continuous governance to forecast, control, and improve costs over time.

![Figure 13.11 – Cost control architecture for agentic AI applications](assets/fig_13_11.png)

*Figure 13.11 – Cost control architecture for agentic AI applications*

The preceding diagram shows how you can control cost across the complete Agentic AI workflow. The process starts with a business task, such as a user request, event, or workflow goal. Before the agent begins execution, the architecture should apply a cost policy that defines the budget, risk tier, model selection rule, and approval boundary. The agent runtime then incurs costs for prompts, retrieval, memory, tool calls, and evaluation. Optimization techniques such as caching, model routing, summarization, batching, and stop rules help reduce unnecessary spend. The final measure is not only the model cost, but the *cost outcome*, which includes cost per task, response quality, latency, and business value.

You should also monitor the main cost metrics shown in the diagram. Tokens drive model inference cost. Retrieval incurs costs for embeddings, vector search, reranking, and storage. Tool calls add cost through API usage, workflow steps, retries, and approvals. Runtime cost comes from containers, functions, queues, memory, and state management. Evaluation cost includes test runs, human review, quality checks, and audits. Continuous cost governance helps you forecast expected usage, control spend with quotas and model-routing rules, and improve the architecture by tuning prompts, retrieval, caching, tools, and workflows over time.

### Understanding cost drivers in Agentic AI architectures

Agentic AI cost grows when the system performs too many reasoning steps, sends too much context to the model, retrieves too many documents, calls expensive tools repeatedly, or retries failed tasks without clear stop rules. A simple chatbot may have one model call per request. An **agentic workflow** may have several model calls, retrieval calls, tool calls, approval steps, and evaluation checks for a single user goal.

You should identify cost drivers at design time. Common cost drivers include input tokens, output tokens, context window size, embedding generation, vector search, reranking, memory reads and writes, workflow execution, tool API calls, evaluation runs, and human review. In production, these should be measured at the workflow level so you can understand the cost of resolving a single ticket, processing a single claim, answering a single support case, or completing a single incident investigation.

### Model selection and right-sizing for cost efficiency

Not every task needs the largest or most capable model. Use smaller or faster models for classification, routing, extraction, formatting, intent detection, and simple summarization. Reserve larger models for complex reasoning, multi-document synthesis, high-risk recommendations, or tasks where quality directly affects business value.

A practical architecture often uses **model routing**. For example, an IT support agent can use a smaller model to classify the issue, a retrieval service to collect runbook context, and a stronger model only when reasoning across conflicting evidence is required. This approach helps you balance quality, latency, and cost. The routing rule should be tested, monitored, and adjusted as business usage changes.

### Optimizing inference frequency and context window usage

**Token economy** is one of the most important cost disciplines for Generative AI and Agentic AI. Large prompts, long conversation history, and excessive retrieved context increase inference cost and latency. You should send only the context needed for the current step. Use metadata filtering, ranking, reranking, summarization, and context compaction before calling the model.

You should also reduce unnecessary model calls. Some steps can be handled with deterministic services, rules, templates, or database queries. For example, checking whether an order is delivered should be an API call, not a model reasoning task. The model should interpret context and assist with decisions, while deterministic systems should handle known business rules wherever possible.

### Leveraging caching and reuse to reduce API and compute costs

Caching can reduce repeated work when the same context, prompt section, policy, document summary, or tool result is used often. You can cache stable policy summaries, frequently retrieved runbooks, common classification results, and repeated response patterns where business rules allow it. Prompt caching can also help when many requests share the same long instruction block or system context.

Caching must be used carefully. Do not cache sensitive information without clear rules for retention and access. Do not reuse stale policy summaries for regulated decisions. For example, a healthcare prior authorization assistant should not rely on an old payer policy summary if the policy has changed. Cache design should include freshness, invalidation, permissions, and auditability.

### Scaling strategies for elastic and cost-aware agent deployment

Agentic AI workloads can be bursty. A marketing campaign, a security incident, a claims batch, or a seasonal retail event may suddenly increase demand. Use elastic compute, queues, workflow services, and backpressure controls so the system can scale without uncontrolled spending. Long-running or low-priority tasks can be moved to asynchronous workflows rather than keeping users waiting for expensive synchronous execution.

You should also define quotas and budgets at multiple levels. Set limits by application, tenant, business unit, user group, agent, tool, and workflow type. If an agent exceeds its step limit, retry limit, or budget threshold, it should stop, summarize progress, and escalate. This prevents denial-of-wallet behavior where a broken workflow keeps consuming model calls, tool calls, or compute resources.

### Monitoring, budgeting, and continuous cost optimization

Agentic AI cost monitoring should connect technical usage to business outcomes. Track model cost, token usage, retrieval cost, tool-call cost, runtime cost, evaluation cost, and human review effort. More importantly, track the cost per completed task, per escalation, per resolved incident, and per customer interaction. These metrics help you decide whether the agent is creating enough value relative to the cost it incurs.

You should review cost regularly with product, engineering, finance, and operations teams. If costs increase, determine whether the cause is user growth, broader context, more retries, poor retrieval quality, inefficient prompts, model routing changes, or tool failures. Continuous optimization may include prompt compression, better retrieval filters, model right-sizing, caching, batching, workflow simplification, and stronger stop rules.

The following table summarizes common Agentic AI cost drivers and the architecture controls you can apply. Use it during design reviews to move the discussion from model price alone to total cost per business task.

| **Cost driver** | **What increases cost** | **Design control** |
| --- | --- | --- |
| Model inference | Large models, long prompts, large outputs, and repeated reasoning steps | Route by task complexity, limit output length, and stop low-value loops. |
| Context and retrieval | Too many documents, weak filters, reranking every request, and stale indexes | Filter by metadata, summarize stable content, cache approved context, and evaluate retrieval quality. |
| Tool and API calls | Repeated retries, non-idempotent actions, slow dependencies, and broad tool access | Use timeouts, idempotency keys, tool budgets, and narrow task-specific APIs. |
| Runtime and workflow | Long-running synchronous tasks, high concurrency, and unmanaged queues | Use asynchronous workflows, autoscaling, backpressure, and workload priorities. |
| Evaluation and governance | Testing every scenario with large models and reviewing every low-risk task manually | Use risk-based evaluation, smaller models for checks, sampling, and policy-driven human review. |

*Table 13.2 – Cost drivers for agentic AI applications*

Cost optimization should not blindly reduce quality. If a smaller model, shorter context, or more aggressive caching leads to incorrect decisions, the business cost may exceed the infrastructure savings. The goal is to find the lowest-cost architecture that still meets quality, safety, latency, and compliance needs.

### Using open models and self-hosted inference for cost control

As model usage grows, you may need to compare managed foundation model APIs with open or available-weight models that you can host yourself. Managed models such as Claude, GPT, Gemini, or managed models through Amazon Bedrock help you move quickly because you do not manage the model infrastructure. However, the cost usually increases with the number of input tokens, output tokens, context size, and feature usage. If your application serves a very large customer base or handles high-volume workflows, you may want more control over inference cost.

Open models such as Llama, Mistral, Kimi, and DeepSeek can give you more control over cost, deployment, customization, and data locality. You can host the model in your own cloud account or private environment and serve it through an inference runtime such as vLLM. This approach can reduce dependency on provider token pricing, but it also means you own more of the platform. You must manage infrastructure, scaling, model evaluation, security, monitoring, and operational support.

The following diagram shows a simple layered architecture for self-hosted LLM inference.

![Figure 13.12 – Layered architecture for self-hosted LLM inference](assets/fig_13_12.png)

*Figure 13.12 – Layered architecture for self-hosted LLM inference*

As shown in the preceding diagram, self-hosted inference is not only a model deployment choice. It is a *layered architecture* where each layer affects cost, performance, and operational ownership. The workload defines demand; the serving layer controls access; vLLM improves request execution; the KV cache affects memory usage; the model layer drives quality and compute needs; the network layer affects multi-GPU scaling; and the infrastructure layer determines hardware and platform costs. As a solutions architect, you should evaluate each layer separately, then optimize the full stack. Let's look at each layer of optimization in detail.

#### Workload layer

The workload layer defines what the model needs to serve. This may include chat, retrieval-augmented generation, agentic AI workflows, batch jobs, coding assistants, or content generation. You should start here because workload shape drives cost. Prompt length, output length, context window, concurrency, latency target, and traffic pattern all affect how much compute and memory the system needs.

For example, a customer support chatbot with short answers has a different cost profile from an agentic AI workflow that retrieves documents, calls tools, and generates long recommendations. Before choosing hardware or a model runtime, you should understand the business task and the expected cost per useful response or completed task.

#### API and serving layer

The API and serving layer controls how users and applications access the model. This layer includes authentication, routing, queues, streaming responses, rate limits, tenant controls, and usage tracking. It helps you protect the inference platform from uncontrolled demand.

For cost control, this layer is important because it can enforce **quotas**, reject abusive traffic, prioritize important workloads, and route requests to the right model. For example, simple classification requests can be routed to a smaller model, while complex reasoning requests can use a larger model.

#### vLLM runtime layer

The vLLM runtime layer manages how inference requests are executed. vLLM is commonly used for high-throughput LLM serving. It helps with scheduling, continuous batching, prefill, decode, and memory-efficient serving. It is not a training framework. Training or fine-tuning still requires a separate ML training stack.

This layer has a direct impact on cost because better batching and scheduling can improve accelerator utilization. If the GPU is underused, you pay for expensive capacity without getting enough useful tokens. A well-tuned runtime helps improve throughput while maintaining acceptable latency.

#### KV cache layer

The KV cache layer stores attention state for active requests. This is especially important for long-context workloads and high-concurrency applications. As context length grows, KV cache memory grows too. This can create pressure on GPU memory, especially HBM.

Efficient KV cache management helps reduce wasted memory and supports better throughput. Techniques such as PagedAttention, cache reuse, prefix caching, and careful context planning can improve cost efficiency. As a solutions architect, you should treat KV cache as a major cost and scaling factor, not just an internal model detail.

#### Model layer

The model layer includes the selected open model, model weights, quantization format, kernels, and inference optimizations. You may choose models such as Llama, Mistral, Kimi, DeepSeek, or a domain-tuned model based on quality, license terms, context length, performance, and deployment support.

Cost optimization at this layer includes model right-sizing, quantization, distillation, and kernel optimization. A smaller or quantized model may be much cheaper to serve, but you must validate quality carefully. The lowest-cost model is not useful if it gives poor answers or increases human review effort.

#### Network layer

The network layer becomes important when inference runs across multiple GPUs or nodes. Large models may require tensor parallelism, pipeline parallelism, or distributed serving. In these cases, network communication can affect latency and throughput.

For NVIDIA-based environments, NCCL is commonly used for collective communication. For AMD-based environments, RCCL plays a similar role. The architecture should consider cluster fabric, bandwidth, latency, placement, and multi-GPU communication patterns. Poor network design can reduce GPU utilization and increase cost per token.

#### Infrastructure and GPU layer

The infrastructure and GPU layer includes compute nodes, storage, monitoring, orchestration, failure recovery, and accelerator capacity. You may use NVIDIA GPUs with the CUDA ecosystem or AMD Instinct GPUs with ROCm, HIP, and RCCL. The right choice depends on model support, software maturity, HBM capacity, cost, performance, and operational readiness.

Self-hosted inference can be cost-effective when you have large-scale usage, predictable demand, strong platform engineering skills, and enough domain data to justify customization. It is less suitable for small or experimental workloads because you may end up paying for idle infrastructure and operational complexity.

A practical strategy is often hybrid. You can use managed foundation models for early adoption, complex reasoning, or workloads where model quality matters most. You can use self-hosted open models for high-volume, well-understood, domain-specific workloads where the economics are clear. As a solutions architect, compare both options using total cost of ownership, including inference cost, infrastructure, operations, licensing, reliability, security, compliance, and time to market.

## Driving cost optimization in the public cloud

Public clouds, such as AWS, Microsoft Azure, and GCP, offer cost-optimization options with a *pay-as-you-go* model. This model allows customers to trade CapEx for variable expenses, paying for IT resources as they consume them. OpEx is usually lower due to economies of scale. It can be cost-effective to be in the cloud and benefit from continued price reductions that occur over time. The other advantage is that you get additional tools and functionality out of the box with a cloud provider such as AWS, which helps you achieve better agility.

You need a different mindset when defining the cloud cost structure model, as it differs from traditional cost models, which most enterprises have been following for decades. You have all the infrastructure available at your fingertips in the cloud, which requires greater control and regulation. Clouds provide several tools for cost governance and regularization. For example, in AWS, you can set up service limits for each account so the development team cannot utilize more than 10 servers, and production can have the required number of servers and databases with a buffer.

All resources are associated with cloud accounts, so it is easy to keep IT resource inventories in a single place and monitor their utilization. In addition to that, you get tools to collect data across various IT resources and provide suggestions. As shown in the following screenshot, AWS Trusted Advisor crawls through all resources in the account and offers cost-saving recommendations based on resource utilization:

![Figure 13.13 – Cost-saving suggestions from AWS Trusted Advisor](assets/fig_13_13.png)

*Figure 13.13 – Cost-saving suggestions from AWS Trusted Advisor*

In the preceding screenshot, AWS Trusted Advisor has detected an idle load balancer and advises shutting it down to save monthly costs of up to $40. Further checks have identified a Lambda function with a high error rate, which needs to be fixed to reduce costs.

The cloud can provide an excellent value proposition for cost-saving. To begin with, you can create a hybrid cloud, where you establish connectivity between your on-premises data center and the cloud. You can move development and test servers to the cloud to determine the cost structure and potential savings. Once you have set up cost governance in the cloud, move more workloads as per the cost-benefit analysis. However, you need to assess your workload and whether it can be moved to the cloud and, if so, define a strategy. You learned about cloud migration in *Chapter 5*, *Cloud Migration and Hybrid Cloud Architecture Design*.

Public cloud providers increasingly offer managed services, reducing infrastructure maintenance and the overhead of configuring alerts and monitoring. Managed services can lower TCO as adoption increases.

The public cloud offers savings plans or reserved instances, which allow organizations to commit to a certain amount of usage in exchange for a significantly lower price compared to on-demand rates. By analyzing resource usage data, organizations can make informed decisions about purchasing these plans, aligning their commitments with actual usage patterns to maximize cost savings.

Incorporating savings plans into a cloud cost optimization strategy enables organizations to strike a balance between flexibility and cost efficiency. Organizations can retain the pay-as-you-go model's agility for variable workloads while capitalizing on savings plans for predictable, steady usage, ensuring they optimize their cloud expenditure effectively.

Green IT refers to the environmentally responsible and eco-friendly use of computers and their resources. It encompasses practices such as reducing energy consumption, minimizing e-waste, and designing data centers that are less energy-intensive. Let's learn more about it.

## Green IT and its influence on cost considerations

Green IT, also known as **green computing**, refers to environmentally sustainable computing or IT. It is the study and practice of using computers and IT resources in a more efficient and environmentally sustainable way. Green IT practices can significantly influence cost considerations in several ways:

- **Energy efficiency**: Utilizing energy-efficient hardware and practices can reduce the power consumption of data centers and IT infrastructure, leading to substantial savings in electricity costs. For example, using Energy Star-rated equipment or optimizing data center layouts for cooling can lower energy bills.
- **Virtualization**: Virtualizing servers and storage can lead to a reduction in physical hardware needs. This reduces energy consumption and costs associated with cooling and minimizes the space required for data centers.
- **Cloud computing**: Moving to cloud services can be more energy-efficient than maintaining on-premises data centers. Cloud providers often have economies of scale and more modern, efficient, and green data centers. This can translate into lower costs for power and cooling and reduced carbon footprints.
- **Hardware recycling and reuse**: Proper IT equipment recycling and reuse can lead to cost savings. Companies can recoup some of their initial investment by recycling or selling old equipment. Additionally, buying refurbished hardware can be significantly cheaper than new purchases.
- **Telecommuting**: Promoting remote work reduces the need for office space, energy consumption, and employee commuting costs. This can result in direct and indirect cost savings for the organization and employees while also benefitting the environment.
- **Electronic document management**: Reducing paper use through electronic document management systems can lead to cost savings on paper, printing, and storage, as well as the environmental benefits of less paper waste.
- **Sustainable IT procurement**: Choosing suppliers and products that prioritize sustainability can result in long-term cost savings. Products designed to be more durable or with longer extended warranties may have higher upfront costs but a lower total cost of ownership over time.
- **Maintenance optimization**: Regular maintenance and updates can extend the life of IT equipment, delaying the need for costly replacements and reducing electronic waste.
- **IT asset disposal**: Efficiently managing IT asset disposal can reduce waste management costs and ensure compliance with environmental regulations, avoiding potential fines.
- **Carbon credits**: Green IT practices can reduce energy costs and emissions, but they do not automatically generate carbon credits. An eligible emissions-reduction project may earn tradable credits only after meeting the applicable program's requirements and completing independent validation and verification. The ability to use those credits against carbon taxes depends on local regulations.

Green IT can lead to significant cost savings for organizations by reducing energy consumption, minimizing waste, optimizing equipment usage, and improving overall sustainability. These savings often offset the initial investment required to implement green IT initiatives.

For Agentic AI applications hosted on AWS, cost-effective and sustainable design should include model right-sizing, efficient inference, managed scaling, and accelerator selection. You can reduce waste by routing simple tasks to smaller models, batching compatible inference requests, caching stable context, shutting down idle development environments, and selecting suitable infrastructure for training or inference workloads. When evaluating AWS Trainium, Inferentia, GPUs, serverless services, or managed model APIs, compare cost, utilization, latency, model compatibility, operational effort, and sustainability goals.

## Summary

Cost optimization is a continuous effort spanning application inception, proof of concept, implementation, and post-production operations. You need to continuously review architectural decisions and cost-saving opportunities because workload demand, technology options, pricing models, and business priorities change over time.

In this chapter, you learned about the key design principles for cost optimization. Before making any purchase decision, you should consider the total cost of ownership across the full software, hardware, cloud, and operational lifecycle. Budget planning and forecasting help you stay on the path to cost optimization. You should also track expenditures and seek continuous optimization opportunities by managing demand without compromising user experience or business value.

You learned about cost optimization techniques such as reducing architectural complexity, increasing IT efficiency, applying standardization and governance, monitoring cost usage, and using reports and alerts to control spending. You also learned how cloud cost optimization helps you improve value through right-sizing, tagging, forecasting, budget controls, savings recommendations, and service-level cost visibility. Sustainability is also an important cost consideration, and you learned how green IT practices can influence architecture decisions.

You also learned how cost optimization changes for Generative AI and Agentic AI applications. For Agentic AI systems, you need to optimize the total cost of the task, not just the foundation model call. Model inference, token usage, context window size, retrieval, vector storage, memory, tool calls, workflow orchestration, evaluation, and human review all contribute to cost. You learned how to apply model right-sizing, caching, batching, prompt and context optimization, quota controls, and cost-per-task monitoring.

You also explored how open models and self-hosted inference can help control cost at large scale. Managed foundation models can help you move quickly, while self-hosted models using serving runtimes such as vLLM can provide more control when you have high request volume, predictable demand, strong platform engineering maturity, and a clear business case. As you learned, this approach requires careful planning across the workload, serving layer, KV cache, model layer, network, infrastructure, and GPU platform.

Automation and agility are major factors in increasing resource efficiency, and DevOps can provide extensive automation. In the next chapter, you will learn about various DevOps components and strategies to deploy your workload efficiently and consistently.

