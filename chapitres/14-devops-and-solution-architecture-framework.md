# Chapter 14: DevOps and Solution Architecture Framework

In the previous chapter, you explored how to create a cost-aware architecture and how to continually optimize costs without compromising performance. Automation and cross-team collaboration are crucial for developing robust applications and reducing costs. In this chapter, you will explore DevOps, a methodology that fosters collaboration between development and operations teams and automates application deployment and monitoring.

In traditional environments, the development and IT operations teams work in silos. The development team gathers requirements from business owners and develops the applications. System administrators are solely responsible for operations and for meeting uptime requirements. These teams generally have little direct communication throughout the development lifecycle, and each team rarely understands the other's processes and needs.

Each team has its own tools, processes, and redundant approaches, sometimes resulting in conflict. For example, the development and **quality assurance** (**QA**) teams could test the build on a specific **operating system** (**OS**) patch. However, the operations team deploys the same build on a different OS version in the production environment, causing issues and delivery delays.

DevOps is a methodology that promotes collaboration and coordination between developers and operations teams to deliver products or services continuously. This approach is particularly useful in organizations where teams rely on multiple applications, tools, technologies, platforms, databases, and devices to develop or deliver a product or service. Although there are different approaches to DevOps culture, they all aim to achieve a common goal. DevOps aims to deliver a product or service in the shortest time possible by increasing operational efficiency through shared responsibilities.

Security is the top priority for any application, and security incidents can have a severe business impact. Despite this, security is often an afterthought in the deployment process, treated as a separate concern handled reactively by specialized security teams within an organization.

Security can be embedded as a crucial part of the DevOps process by implementing DevSecOps. DevSecOps integrates security early and throughout the software development life cycle, thus breaking down silos and fostering collaboration between development, operations, and security teams. DevSecOps helps deliver without compromising quality, reliability, stability, resilience, or security.

In this chapter, you will learn about the following DevOps topics:

- Introducing DevOps
- Understanding the components of DevOps
- Platform engineering and internal developer platforms
- Continuous integration/continuous deployment (CI/CD)
- Introducing DevSecOps for security
- Combining DevSecOps and CI/CD
- Implementing a CD strategy
- Best practices for choosing the right deployment strategy
- Implementing continuous testing in the CI/CD pipeline
- Using DevOps tools for CI/CD
- Implementing DevOps best practices
- Building DevOps and DevSecOps in the cloud
- DevOps for generative AI and agentic AI applications

By the end of this chapter, you will understand the importance of DevOps in application deployment, testing, and security. You will also understand the best practices of DevOps and DevSecOps and their different implementation tools and techniques.

## Introducing DevOps

In a **development and operations** (**DevOps**) approach, the development and operations teams work collaboratively during the build and deployment phases of the software development lifecycle, sharing responsibilities and providing continuous feedback. The software builds are tested frequently throughout the build phase in production-like environments, allowing the early detection of defects.

DevOps is a combination of culture and practices. It requires organizations to change their culture by breaking down the barriers between all teams in the product development and delivery lifecycle. DevOps is not just about development and operations; it involves the entire organization, including management, business/application owners, developers, QA engineers, release managers, the operations team, and system administrators.

Speed enables organizations to stay ahead of the competition and address customer requirements quickly. Good DevOps practices encourage software development engineers and operations professionals to work better together. This results in closer collaboration and communication, leading to shorter time-to-market, more reliable releases, improved code quality, and better maintenance.

Sometimes with DevOps, you will find that a software application's development and operations are handled by a single team, where engineers work across the entire application life cycle. Such a team needs to develop a range of skills that extend beyond a single function. Application testing and security teams may also work more closely with the operations and development teams from the inception to the production launch of an application.

Developers benefit from feedback from operations teams and develop strategies for testing and deployment.

System administrators do not have to implement defective or untested software in production environments because they participate in the **build phase**. As all stakeholders in the software development and delivery lifecycle collaborate, they can evaluate the tools they intend to use at each step of the process, verify compatibility across devices, and determine which tools can be shared across teams.

DevOps is gaining popularity as the preferred operating culture, especially for organizations that leverage cloud or distributed computing technologies. Let's learn about some of the various benefits of DevOps and why it is essential for your application workload.

### Understanding the benefits of DevOps

The goal of DevOps is a CI/CD model that can make the software development life cycle repeatable, reliable, stable, resilient, and secure. These characteristics of the model improve operational efficiency. To achieve this goal, teams must collaborate and participate in the development and delivery process. All technical team members should have experience with the processes and tools involved in the development pipeline.

A mature DevOps process provides many benefits, as shown in the following diagram:

![Figure 14.1 – Benefits of DevOps](assets/fig_14_01.png)

*Figure 14.1 – Benefits of DevOps*

The benefits provided by DevOps are elaborated on here:

- **Speed and rapid delivery**: A DevOps model enables organizations to respond quickly to customers' changing business needs by automating end-to-end pipelines, from code build through deployment to production. Delivering features and bug fixes faster helps organizations innovate, expand their market, and gain a competitive edge.
- **Reliability**: DevOps processes provide checks to ensure delivery quality and the safety of rapid application updates. DevOps practices such as CI and CD embed automated testing and security checks to ensure a positive end-user experience.
- **Scalability**: DevOps helps scale your infrastructure and applications on demand by incorporating automation throughout the process.
- **Collaboration**: The DevOps model fosters a culture of ownership, in which teams consider their actions. The operations and development teams work together under a shared-responsibility model. Collaboration simplifies the process and increases efficiency.
- **Security**: In an agile environment, frequent changes require stringent security checks. The DevOps model automates security and compliance best practices, monitors them, and takes corrective action.

Teams take full ownership of the services they deliver, often beyond the traditional scope of their roles, and develop a customer-centric mindset to solve any issue. Let's look at the different components of DevOps processes.

## Understanding the components of DevOps

DevOps tools and automation bring together development and system operations. The following are the critical components of a DevOps practice:

- Platform engineering and internal developer platforms
- CI/CD
- Continuous monitoring and improvement
- Infrastructure as code
- Configuration management

A common best practice across all the elements is **automation**. Automation can involve scripts, templates, and other tools. In a thriving DevOps environment, infrastructure is managed as code. Automation enables DevOps teams to set up and tune test and production environments rapidly. Let's explore more details about each component.

## Platform engineering and internal developer platforms

As DevOps adoption expands across many teams, you may find that every team builds its own deployment pipelines, infrastructure templates, security controls, monitoring dashboards, and operational processes. Although this gives teams flexibility, it can also lead to duplication, inconsistent controls, and a heavy learning burden for developers. Platform engineering addresses this challenge by providing a shared set of reusable capabilities that product teams can consume through self-service interfaces.

Platform engineering applies product management practices to the internal technology platform used by developers. A dedicated platform team builds and operates common capabilities for application delivery, infrastructure provisioning, security, observability, and operations. Product teams can use these capabilities without needing to understand every underlying cloud service, Kubernetes configuration, network policy, or compliance requirement.

The resulting **internal developer platform** (**IDP**) provides a consistent path from application development to production operation. It may include a developer portal, service catalog, approved application templates, infrastructure automation, CI/CD pipelines, security policies, secrets management, observability, cost controls, and operational runbooks. The platform does not need to be a single product. It is usually an integrated collection of tools, APIs, templates, workflows, and documentation presented through a consistent developer experience.

### Providing golden paths for application delivery

A key platform engineering concept is the **golden path**. A golden path is a recommended and supported approach for building and operating a particular type of application. It gives developers a tested starting point without preventing them from selecting a different approach when the use case requires it.

For example, your organization may provide separate golden paths for a containerized microservice, a serverless API, an event-driven application, a data pipeline, and an Agentic AI application. When a team selects the microservice template, the platform can create the source repository, application structure, build pipeline, container image repository, deployment configuration, monitoring dashboard, security scans, and service ownership record.

The golden path should reduce the number of decisions developers must make for routine work. However, you should avoid making it too restrictive. Product teams still need flexibility when their workloads have varying performance, security, data, or availability requirements. The platform should make the recommended approach easy while providing a governed exception process for specialized workloads.

### Designing self-service capabilities

Self-service is an important part of an internal developer platform. Developers should be able to request common resources without opening tickets and waiting for a central infrastructure team. For example, a developer may use a portal or command-line interface to create a development environment, provision a database, register an API, deploy a service, request a secret, or view production telemetry.

Behind the self-service interface, the platform should use automation to apply organizational standards. Infrastructure-as-code templates can configure networking, encryption, logging, backups, tagging, and access controls. Policy-as-code checks can validate the configuration before deployment. CI/CD workflows can perform unit testing, vulnerability scanning, software dependency checks, and deployment approval.

Self-service does not mean unrestricted access. Identity and access management should determine which users can provision resources, access environments, or perform deployments. High-risk actions, such as modifying production network rules or deleting a database, may still require approval. The platform should provide speed while maintaining clear security and operational boundaries.

### Treating the platform as an internal product

An internal developer platform should be managed as a product rather than as a one-time infrastructure project. The platform team should understand its users, publish supported capabilities, collect feedback, prioritize improvements, and measure adoption. Developers are the platform's customers, so usability and reliability directly influence whether they adopt it.

You should start by identifying the most common sources of delivery friction. These may include long environment provisioning times, inconsistent pipelines, difficult cloud account setup, fragmented monitoring, or repeated security reviews. The first platform capabilities should address these high-value problems rather than trying to support every possible technology from the outset.

For example, a banking organization may first create a standard platform path for customer-facing APIs. The path can include private networking, API authentication, encryption, audit logging, dependency scanning, approval workflows, and deployment to approved environments. This allows product teams to deliver APIs faster while helping security and compliance teams verify that mandatory controls are applied consistently.

### Platform architecture and shared services

From an architecture perspective, an internal developer platform commonly includes a developer experience layer, an automation layer, and a shared-services layer. The developer experience layer provides the portal, service catalog, templates, APIs, and documentation. The automation layer manages infrastructure provisioning, builds, testing, deployments, policy checks, and environment promotion. The shared services layer provides identity, secrets, networking, artifact storage, observability, security scanning, cost monitoring, and audit logging.

You should define clear ownership boundaries across these layers. The platform team usually owns the platform capabilities and supported templates. Product teams own their application code, business logic, service-level objectives, and production outcomes. Security, networking, cloud operations, and compliance teams may own specific policies or shared controls that the platform automates.

This ownership model prevents the platform team from becoming a bottleneck or assuming responsibility for every application. The platform enables product teams, but it does not remove their responsibility for designing, testing, and operating their services.

### Supporting generative AI and agentic AI delivery

Platform engineering also becomes important when multiple teams begin building Generative AI and Agentic AI applications. Without shared platform controls, teams may connect directly to different models, duplicate retrieval pipelines, expose enterprise tools inconsistently, and apply different security and evaluation practices.

You can provide an AI application golden path that includes an approved model gateway, a prompt and policy registry, retrieval and memory services, a tool gateway, an evaluation pipeline, observability, and audit logging. The platform can also provide templates for retrieval-grounded assistants, governed tool-using agents, and workflow-based agents that require human approval. The platform should give each agent a distinct identity with least-privilege access to the tools, data, and actions it needs to do its job. When an agent acts on behalf of a user, its effective permissions should be limited to the intersection of its own permissions and that user's permissions. These controls should extend to retrieved content and derived AI data, including embeddings, summaries, and memory, so agents cannot expose information that the user is not authorized to access.

The golden path should also include runtime guardrails that enforce tool permissions, validate tool inputs and outputs, restrict network access, and apply token, request, and execution budgets. Sensitive or irreversible actions should require human approval. To support safe rollout, the platform can provide sandbox testing, evaluations before deployment, staged releases with limited users and permissions, and mechanisms to pause agents or roll back changes when failures or policy violations occur.

For example, when a team creates a customer support agent, the platform can provision an isolated environment, assign the agent an identity, connect it to approved model endpoints, and configure access to customer records within the requesting user's permissions. It can register authorized tools, require approval for actions such as issuing refunds, and test for unauthorized data access and unsafe tool use. The team can then release the agent to a limited group while monitoring latency, tool failures, policy violations, and task outcomes before expanding access. This helps teams move from experimentation to production while maintaining consistent governance.

### Measuring platform success

You should measure the platform by the outcomes it creates rather than by the number of tools it contains. Useful measures include the time required to create a service, environment provisioning time, deployment frequency, change failure rate, recovery time, platform adoption, developer satisfaction, security-policy compliance, and the percentage of services using approved templates.

You should also watch for signs that the platform is becoming too complex. If developers frequently bypass it, maintain separate pipelines, or open many support tickets, the platform may not be meeting their needs. Platform engineering succeeds when the preferred path is also the easiest.

As a solutions architect, you should use platform engineering to balance developer autonomy with enterprise control. A well-designed internal developer platform allows teams to deliver applications faster while consistently applying security, reliability, observability, cost, and compliance requirements. It turns proven architecture decisions into reusable capabilities, helping the organization scale DevOps practices across traditional, cloud-native, Generative AI, and Agentic AI workloads.

## Continuous integration/continuous deployment

In **CI,** developers commit code frequently to a code repository. The code is built frequently. Each build is tested using automated unit tests and integration tests. In **CD,** you go further and frequently deploy your code in production. Builds are deployed to test environments and are tested using automated and possibly manual tests. Successful builds pass tests and are deployed to staging or production environments.

The following diagram illustrates the impact of CI versus CD in the software development life cycle:

![Figure 14.2 – CI/CD](assets/fig_14_02.png)

*Figure 14.2 – CI/CD*

As shown in the preceding diagram, CI refers to the software development lifecycle's building and unit testing stages. Every update committed to the code repository triggers an automated build and test. CD is an essential aspect of CI that extends the CI process further to deploy the build in production. In CI/CD practices, several people work on the code. They all must use the latest working build for their efforts. Code repositories maintain multiple versions of code and make it accessible to the team. You check out the code from the repository, make changes, write new code in your local copy, compile and test it, and frequently commit it back to the main repository. In CI/CD, software development lifecycle phases such as code, build, deploy, and test are automated using the DevOps pipeline.

CI automates most of the software release process. It creates an automated flow that builds, tests, and then stages the update. However, a developer must manually trigger the final deployment to a live production environment. It expands upon CD by deploying all code changes to testing and/or production environments after the build stage. Developers will always have a tested, deployment-ready build if CD is implemented correctly.

The following diagram illustrates everything related to the automation of an application, ranging from code commits into a code repo to the deployment pipeline. It shows an end-to-end flow from the build to the production environment, where the developer checks the code change into the repository, and the CI server pulls it. The CI server triggers a build to create a deployment package containing new application binaries and their corresponding dependencies. These new binaries are deployed in a targeted development or testing environment. Binaries also get checked into the artifact repository for safe version-controlled storage:

![Figure 14.3 – CI/CD for DevOps](assets/fig_14_03.png)

*Figure 14.3 – CI/CD for DevOps*

A robust CD pipeline also automates the provisioning of infrastructure for testing and production environments and enables monitoring and management of both. CD does not mean that every change the developer commits goes into production. Instead, it means that every change is *ready* to go into production. When the changes are staged and tested in the staging environment, a manual approval process is initiated, giving the green signal to deploy to production. Thus, in CD, deploying to production becomes a business decision and is still automated with tools.

### Continuous monitoring and improvement

Continuous monitong helps us understand the impact of application and infrastructure performance on the customer. You can learn how code changes impact users by analyzing data and logs. Active monitoring is essential in the era of 24/7 services and constant updates to applications and infrastructure.

You can proactively monitor services by creating alerts and performing real-time analysis. You can track various metrics to assess and improve your DevOps practice.

Examples of DevOps-related metrics are as follows:

- **Change volume**: This is the number of user stories developed, lines of new code, and bugs fixed.
- **Deployment frequency**: This indicates how often a team deploys an application. This metric should generally remain stable or show an upward trend.
- **Lead time from development to deployment**: The time from the start of a development cycle to the end of deployment can be used to identify inefficiencies in the release cycle's intermediate steps.
- **Percentage of failed deployments**: The percentage of deployments that failed, including those that resulted in outages, should be low. This metric should be reviewed alongside the change volume. Analyze potential failure points when the change volume is low, but the number of failed deployments is high.
- **Availability**: Track how many releases caused failures that possibly resulted in violations of **service-level agreements** (**SLAs**). What is the average downtime for the application?
- **Customer complaint volume**: The number of complaint tickets filed by customers indicates the quality of your application.
- **Percentage change in user volume**: The number of new users signing up for your application, along with the resulting increase in traffic, can help you scale your infrastructure to match the workload.

After deploying builds to the production environment, monitor application performance. As we discussed automating environments, let's explore **Infrastructure as Code** (**IaC**) in detail.

### Infrastructure as code

Provisioning, managing, and even deprecating infrastructure is a costly activity in terms of human effort. Furthermore, errors can arise from repeated attempts to manually build and modify environments. Whether working from prior experience or a well-documented runbook, a person may still make a mistake.

We can automate the task of creating a complete environment. Task automation can reduce the effort required for repetitive tasks.

With IaC, we can define our infrastructure as templates. A single template may consist of part or all of an environment. More importantly, this template can be reused to create the same environment.

In IaC, infrastructure is spun up and managed using code. An IaC model helps you interact with infrastructure programmatically at scale and avoid human errors by automating resource configuration. That way, you can work with infrastructure the same way you would with code by using code-based tools. As the infrastructure is managed through code, the application can be deployed using a standardized method, and any patches and versions can be updated repeatedly without errors.

Some of the most popular IaC scripting tools are Ansible, Terraform, Azure Resource Manager, Chef, Puppet, AWS **Cloud Development Kit** (**CDK**), and AWS CloudFormation.

```yaml
AWSTemplateFormatVersion: '2010-09-09'
Description: Creates a secure Amazon S3 bucket with a configurable name.

Parameters:
  S3BucketName:
    Type: String
    Description: Enter a globally unique Amazon S3 bucket name.
    MinLength: 3
    MaxLength: 63

Resources:
  BookStorageBucket:
    Type: AWS::S3::Bucket
    DeletionPolicy: Retain
    UpdateReplacePolicy: Retain
    Properties:
      BucketName: !Ref S3BucketName

      BucketEncryption:
        ServerSideEncryptionConfiguration:
          - ServerSideEncryptionByDefault:
              SSEAlgorithm: AES256

      OwnershipControls:
        Rules:
          - ObjectOwnership: BucketOwnerEnforced

      PublicAccessBlockConfiguration:
        BlockPublicAcls: true
        BlockPublicPolicy: true
        IgnorePublicAcls: true
        RestrictPublicBuckets: true

      VersioningConfiguration:
        Status: Enabled

      Tags:
        - Key: Name
          Value: ArchitectureBookStorage
        - Key: ManagedBy
          Value: AWSCloudFormation

Outputs:
  BucketName:
    Description: Name of the created Amazon S3 bucket.
    Value: !Ref BookStorageBucket

  BucketArn:
    Description: ARN of the created Amazon S3 bucket.
    Value: !GetAtt BookStorageBucket.Arn
```

The preceding code creates Amazon S3 object storage with a user-defined storage name, as shown below:

![Figure 14.4 – IaC using AWS CloudFormation](assets/fig_14_04.png)

*Figure 14.4 – IaC using AWS CloudFormation*

After execution of the code, the Amazon S3 bucket is created, as you can see in **Resources**:

![Figure 14.5 – Automated AWS S3 object storage creation using AWS CloudFormation](assets/fig_14_05.png)

*Figure 14.5 – Automated AWS S3 object storage creation using AWS CloudFormation*

Multiple teams can use the provided code to create any amount of Amazon S3 storage. As data is so essential, the admin chose to add the bucket `"DeletionPolicy": "Retain"`, which ensures storage does not get deleted when infrastructure comes down and that data is safe.

You can see how you can implement standardization, consistency, and compliance across organizations using IaC. Configuration management is another vital aspect of the DevOps process. Let's learn more about it.

### GitOps and policy as code

GitOps extends infrastructure as code by using Git as the approved source of truth for application and infrastructure configuration. Instead of changing a production environment manually, you submit a change through a **pull request**. Automated checks validate the configuration, reviewers approve it, and a reconciliation controller applies it to the target environment. The controller continues comparing the running environment with the approved configuration in Git and identifies or corrects configuration drift.

Policy as code adds governance to this workflow. You express requirements such as encryption, network restrictions, resource tagging, approved container images, secrets handling, and deployment approvals as machine-readable rules. The delivery pipeline evaluates these rules before a change reaches production. Critical violations can block deployment, while lower-risk issues can generate warnings for the team.

Consider a SaaS company that operates customer-facing services on Kubernetes. A development team wants to deploy a new version of its payment service and increase the number of replicas from four to eight. Instead of changing the cluster directly, the developer updates the application manifest in Git and creates a pull request. The pipeline verifies the configuration, scans the container image, and checks whether the requested capacity is within the approved limit.

Policy-as-code checks then confirm that the container image comes from an approved registry, resource limits are defined, secrets are referenced from a managed secrets service, and the service does not create an unauthorized public endpoint. After the change passes these checks and receives approval, the GitOps controller deploys it to the cluster.

If someone later manually modifies the production configuration, the controller detects that the running environment no longer matches Git. Depending on the organization's policy, it can restore the approved configuration automatically or alert the operations team for review. This creates a clear audit trail and helps the team recover from configuration drift.

The same approach can govern Generative AI and Agentic AI applications. You can store model routing rules, prompt versions, retrieval settings, tool definitions, agent skills, and approval thresholds in Git. For example, a policy can prevent a customer support agent from receiving direct access to a refund tool unless the workflow includes an approval step. An AI assistant may propose a configuration change, but it should submit the change through the same review, testing, and approval process as a human developer.

As a solutions architect, you should protect Git repositories, pipelines, and reconciliation controllers because they become part of the production security boundary. Use strong access controls, protected branches, required reviews, limited controller permissions, and managed secrets. GitOps and policy as code together help you give teams a fast, repeatable delivery process while maintaining security, compliance, and operational control.

### Configuration management

**Configuration management** (**CM**) is the process of using automation to standardize resource configurations across your entire infrastructure and applications. CM tools such as Chef, Puppet, and Ansible can help you manage IaC and automate most system administration tasks, including provisioning, configuring, and managing IT resources.

By automating and standardizing resource configurations across the development, build, test, and deployment phases, you can ensure consistency and eliminate misconfiguration-related failures. CM can also increase the productivity of your operations by allowing you to deploy the same configuration to hundreds of servers automatically at the push of a button. CM can also be leveraged to deploy changes to configurations.

Although you can use registry settings or databases to store system configuration settings, a CM application allows you to maintain version control as well, in addition to storage. CM is also a way to track and audit configuration changes. If necessary, you can even maintain multiple configuration settings versions for various software versions.

CM tools include a controller machine that manages server nodes. For example, Chef requires a client agent application to be installed on each server to manage it, and a master Chef application to be installed on the controller machine. Puppet also works the same way with a centralized server. However, Ansible has a decentralized approach that does not require installing agent software on the server nodes.

The following table shows a high-level comparison between the various popular configuration management tools:

| **Criterion** | **Ansible** | **Puppet** | **Chef** |
| --- | --- | --- | --- |
| Mechanism | Controller machine applies changes to servers using **Secure Shell** (**SSH**) | Master synchronizes changes to Puppet node | The Chef workstation looks for changes in Chef servers and pushes them to the Chef node. |
| Architecture | Any server can be the controller | Centralized control by the Puppet master | Centralized control by Chef server |
| Script language | YAML | Domain-specific on Ruby | Ruby |
| Scripting terminology | Playbook and roles | Manifests and modules | Recipes and cookbooks |
| Test execution | Sequential order | Non-sequential order | Sequential order |

*Table 14.1 – Comparison of common configuration management tools*

CM tools provide a domain-specific language and set of features for automation. Some tools have a steep learning curve because teams must learn both the tool and its operating model. Older AWS examples used AWS OpsWorks with Chef or Puppet, but new designs should evaluate current service status and consider modern alternatives such as AWS Systems Manager, EC2 Image Builder, AWS Config, Ansible Automation Platform, Terraform, Kubernetes-native configuration, or managed platform services.

Security has become a priority for any organization, so complete security automation is the need of the hour. Organizations are moving to stronger security controls and monitoring to reduce human error through the DevOps practice known as DevSecOps. In the next section, let's explore **DevSecOps** (short for **development, security, and operations**).

## Introducing DevSecOps for security

We are now more focused on security than ever. In many situations, security is the only way to win customer trust. DevSecOps is about the automation of security and the implementation of security at scale. The development team constantly makes changes, and the DevOps team publishes them in production (changes are often customer-facing). DevSecOps ensures application security in the overall process.

DevSecOps integrates security into the software delivery lifecycle, including code review, dependency scanning, and verification of build artifacts and CI/CD configurations. These checks are embedded in development workflows and automated in delivery pipelines wherever practical, rather than deferred to a separate manual audit at the end. Organizations should adopt DevSecOps to improve speed and agility while maintaining required security controls. Automation provides early feedback, reduces manual effort, and helps teams identify and resolve vulnerabilities before release. While some risks require human review, integrating security throughout development helps prevent validation from becoming a late-stage bottleneck. DevSecOps extends DevOps efficiency by making security a shared responsibility and a built-in part of product delivery.

To institute a DevSecOps approach in your organization, start with a solid DevOps foundation across the development environment, as security is everyone's responsibility. It would be best to embed security in the architecture design from inception to create collaboration between development and security teams. Automate continuous security testing and build it into the CI/CD pipeline to avoid any security gaps. To keep track of any security breach, extend monitoring to include security and compliance by monitoring for drift from the design state in real time. Monitoring should enable alerting, automated remediation, and removal of non-compliant resources.

Codifying everything is essential and opens many possibilities. DevSecOps aims to match the pace of innovation with the pace of security automation. A scalable infrastructure needs scalable security, requiring automatic incident response remediation to implement continuous compliance and validation.

## Combining DevSecOps and CI/CD

A DevSecOps practice must be embedded in every CI/CD pipeline step. DevSecOps ensures the security of the CI/CD pipeline by managing the proper access and roles assigned to each server and making sure the build servers, such as Jenkins, are hardened against security vulnerabilities. In addition to that, you need to ensure that all artifacts are validated and code analysis is in place.

It is advisable to be ready for incident response by automating continuous compliance validation and incident response remediation. For instance, if an organization needs to comply with the **Payment Card Industry Data Security Standard** (**PCI-DSS**), continuous compliance validation would involve setting up automated tools and processes to constantly check that the handling, processing, and storage of credit card information meet PCI-DSS requirements.

The following diagram shows multiple stages for testing security boundaries, identifying issues, and checking compliance with policies as early as possible:

![Figure 14.6 – DevSecOps and CI/CD](assets/fig_14_06.png)

*Figure 14.6 – DevSecOps and CI/CD*

At each integration point, you can identify different issues, as illustrated in the preceding diagram:

- In the code phase, scan all code to ensure no secret or access key is hardcoded between code lines.
- During the build phase, include all security artifacts, such as the encryption key and access token management, and tag them for easy identification.
- During the test phase, scan the configuration to ensure all security standards are met by the test security team.
- In the deploy and provision phases, ensure all security components are registered. Perform a checksum to ensure no changes have been made to the build files.

> **Note:** A checksum is a technique used to determine the integrity of received files. Operating systems provide a checksum command to validate the file and ensure no changes are made during file transfer.

- Monitor all security standards during the monitor phase. Perform continuous audits and validation automatically.

You can integrate multiple tools into DevSecOps pipelines to identify security vulnerabilities at various stages and aggregate the vulnerability findings.

### Application security testing

**Application security testing** (**AST**), which involves using tools to automate the testing, analysis, and reporting of security vulnerabilities, is a critical component of application development. AST can be broken down into the following four categories to scan for security vulnerabilities in software applications:

- **Software composition analysis** (**SCA**): SCA evaluates the open-source software's security, license compliance, and code quality in a codebase. SCA attempts to detect publicly disclosed vulnerabilities contained within a project's dependencies. Popular SCA tools are OWASP Dependency-Check, Synopsys' Black Duck, WhiteSource, Snyk, and GitLab.
- **Static application security testing** (**SAST**): SAST involves scanning an application's code prior to compilation. These tools provide developers with immediate feedback during the coding process, allowing for the early correction of issues before the code build phase. As a white-box testing method, SAST analyzes the source code to identify vulnerabilities that could make applications prone to attacks. Its key advantage is its integration early in the DevOps cycle, during the coding stage, as it does not require a functioning application or code execution. Popular SAST tools include SonarQube, PHPStan, Coverity, Snyk, Appknox, Klocwork, CodeScan, and Checkmarx.
- **Dynamic application security testing** (**DAST**): DAST identifies security vulnerabilities by mimicking external attacks on an application while it is running. It assesses the application from the outside, probing exposed interfaces for vulnerabilities. Known as black-box security testing or a web application vulnerability scanner, DAST tools include OWASP ZAP, Netsparker, Detectify Deep Scan, StackHawk, Appknox, HCL AppScan, GitLab, and Checkmarx.
- **Interactive application security testing** (**IAST**): IAST examines code for security vulnerabilities while the application is actively being tested or used, reporting issues in real time without delaying the CI/CD pipeline. IAST tools are typically implemented in QA environments alongside automated functional tests. Notable IAST tools are GitLab, Veracode, CxSAST, Burp Suite, Acunetix, Netsparker, InsightAppSec, and HCL AppScan.

You will learn how to integrate some of the preceding tools into the DevOps pipeline later in the chapter, under the *Building DevOps and DevSecOps in the cloud* section. DevSecOps CI/CD confirms that the code is validated against the corporate security policy.

Modern DevSecOps also needs software supply chain controls. You should scan source code and dependencies, generate a software bill of materials, sign build artifacts, verify artifact provenance, scan container images, prevent hardcoded secrets, and restrict deployment permissions. These controls help you prove what was built, who approved it, which dependencies were included, and whether the deployed artifact matches the approved release.

These controls help avoid infrastructure and application failures in later deployments due to different security configurations. DevSecOps maintains agility and ensures security at scale without affecting DevOps' pace of innovation. Let's learn about the CD strategy in the DevOps pipeline.

## Implementing a CD strategy

CD supports migration from an existing application version to a new version. Some of the most popular techniques to implement through CD are as follows:

- **In-place deployment**: Update the application on a current server.
- **Rolling deployment**: Gradually roll out the new version in the existing fleet of servers.
- **Blue-green deployment**: Gradually replace the existing server with the new server.
- **Red-black deployment**: Instant cutover to the new server from the existing server.
- **Immutable deployment**: Stand up a new set of servers altogether.

Let's explore each option in more detail.

### In-place deployment

In-place deployment is a method of rolling out a new application version on an existing fleet of servers. The update is done in one deployment action, requiring some downtime. Hardly any infrastructure changes are needed for this update. There is also no need to update existing **Domain Name System** (**DNS**) records. The deployment process itself is relatively quick. If the deployment fails, redeployment is the only option for restoration.

In simple terms, you are replacing the existing application version (`v1`) on the application infrastructure with the new version (`v2`). In-place updates are low-cost and fast to deploy.

### Rolling deployment

With a rolling deployment, the server fleet is divided into groups, so it does not need to be updated simultaneously. The deployment process runs both old and new software versions on the same server fleet, but in different subgroups. A rolling deployment approach helps to achieve zero downtime. If a new version deployment fails, only a subset of servers in the entire fleet is impacted, and the risk is minimal because half of the fleet will still be up and running. A rolling deployment helps achieve zero downtime; however, deployment time is slightly longer than with an in-place deployment.

A rolling deployment not only helps achieve zero downtime, enhancing the user experience, but it is also cost-neutral in terms of additional resource allocation. Unlike blue-green deployments that require doubling the environment for a period, rolling deployments update existing resources one by one, avoiding the need for extra infrastructure. While the deployment time might be slightly longer than in-place deployments, this method does not incur additional costs for provisioning extra resources, making it an efficient strategy for continuous delivery without impacting your budget. Let's learn about blue-green deployment now.

### Blue-green deployment

The idea behind blue-green deployment is that your blue environment is your existing production environment carrying live traffic. In parallel, you provide a green environment identical to the blue environment, except that it includes the new version of your code. When it is time to deploy, you route production traffic from the blue to the green environment. If you encounter any issues with the green environment, you can roll it back by reverting traffic to the original blue environment. DNS cutover and swapping auto-scaling groups are the two most common methods for rerouting traffic in blue-green deployments.

Using auto-scaling policies, you can gradually replace existing instances with new ones that host the new version of your application as your application scales out. This option is best used for minor releases and small code changes. Another option is to leverage DNS routing to perform sophisticated load balancing between different versions of your application.

As illustrated in the following diagram, after creating a production environment that hosts the new version of your application, you can use the DNS route to shift a small portion of traffic to the new environment:

![Figure 14.7 – Blue-green deployment with gradual DNS cutover](assets/fig_14_07.png)

*Figure 14.7 – Blue-green deployment with gradual DNS cutover*

Test the green environment with a fraction of production traffic in a canary analysis. If the environment has functional issues, you can immediately tell and switch traffic back before impacting your users significantly. Continue to gradually shift traffic, testing the green environment's ability to handle the load. Monitor the green environment to detect issues, providing an opportunity to change traffic back, thus limiting the blast radius. Finally, decommission the blue environment and release the resources when all the metrics are correct.

Blue-green deployment helps to achieve zero downtime and provides easy rollback. You can customize the deployment time to suit your needs. However, these zero-downtime periods come with a cost, as this approach requires maintaining two identical production environments: one active (blue) and one idle (green). The need to duplicate the environment means higher operational costs due to the additional resources required. However, this cost is often justified by the value it provides in risk mitigation and an uninterrupted user experience.

### Red-black deployment

Before standing up a new version of a system in a red-black deployment, perform canary testing. The canary replaces around 1 percent of its existing production system with the latest version of the application and monitors the newest version for errors. The system is deemed ready for deployment if the canary clears this initial test. A new system version is brought online alongside the old version in preparation for the switchover. The initial capacity of the new system is set manually by examining how many instances are currently running in production and setting this number as the desired capacity for the new auto-scaling group. Once the new system is up and running, both systems are red. The current version is the only version accepting traffic.

The system is then cut over from the existing version to the new version using the DNS service. At this point, the old version is considered black; it is still running but not receiving any traffic. If any issues are detected with the new version, reverting becomes as simple as pointing the DNS server back to the old version's load balancer.

Red-black deployment, also known as a **dark launch,** is slightly different from blue-green deployment. In red-black deployment, you perform a sudden DNS cutover from the old version to the new version, whereas in blue-green deployment, DNS traffic is gradually increased to the new version. Blue-green deployments and dark launches can be combined to deploy both software versions side by side. Two separate code paths are used, but only one is activated. A feature flag activates the other code path. This deployment can be used as a beta test where you can explicitly enable the new features.

Red-black deployment, similar to blue-green deployment, involves running two identical environments to ensure zero downtime and facilitate easy rollbacks. The cost implications primarily stem from the need to double resources during the deployment phase. You will have a "red" environment (the current live version) and a "black" environment (the new version). Both environments must be fully operational, which effectively doubles the resource requirements, including compute, storage, and network resources, during the transition period. While this approach significantly reduces deployment risks and provides a seamless user experience, the duplicated environment increases costs. However, since the additional resources are needed only during the deployment window, this cost is temporary and can be considered an investment in stability and reliability.

### Immutable deployment

An immutable or disposable upgrade is more straightforward if your application has unknown dependencies. An older application infrastructure that has been patched and re-patched over time becomes increasingly difficult to upgrade. This type of upgrade technique is more common in an immutable infrastructure.

During the new release, a new set of server instances is rolled out by terminating older instances. For disposable upgrades, you can set up a cloned environment with deployment services such as Chef, Puppet, Ansible, and Terraform, or use them in combination with an auto-scaling configuration to manage the updates.

In addition to downtime, you must consider costs when designing your deployment strategy. Consider the number of instances you need to replace and your deployment frequency to determine the cost. Use the approach that best fits, taking your budget and downtime into consideration.

In this section, you learned about CD strategies with different trade-offs in deployment speed, downtime, cost, and rollback. The next section explains how to choose among them.

## Best practices for choosing the right deployment strategy

Choose a deployment strategy based on the application's requirements. Consider the following guidance:

- **In-place deployment**: In-place deployment is ideal for scenarios where simplicity is key, and the application is relatively small or has a limited user base. For instance, updating a company's internal tool with a small team fits this approach well. It involves updating the application on the current server, and it can cause downtime. This strategy is not the best fit for large-scale or high-availability applications. A notable example would be updating a small-scale web service overnight when user traffic is low. It is crucial to have a rollback strategy in case the update fails to restore the previous version and minimize disruption quickly.
- **Rolling deployment**: Rolling deployment is suitable for applications that need minimal downtime but do not require additional resources. This approach updates the application gradually across the existing fleet of servers. An example would be deploying an update to an e-commerce website's servers in stages, ensuring that only a portion of users experience potential issues at any given time. However, this method is unsuitable for applications that cannot handle multiple versions simultaneously. Continuous monitoring of application performance during the deployment is key to addressing issues as they arise.
- **Blue-green deployment**: Blue-green deployment is best for critical applications where zero downtime is essential. A financial services company might use this strategy to update its customer-facing application. Once the green environment has been thoroughly tested and is ready, traffic is switched from blue to green. This method requires double the resources but offers a seamless user experience and quick rollback capability. It is crucial to ensure that load-balancing and DNS-switching mechanisms are robust and reliable.
- **Red-black deployment**: Red-black deployment is similar to blue-green deployment but focuses on a faster cutover to the new version. It is particularly effective for quickly releasing new versions and is often used in containerized environments. For example, a media streaming service might deploy a new version of its platform using this strategy, ensuring that new features are immediately available to all users. While it offers rapid release and immediate switching, thorough testing of the new version is crucial as rollback involves reverting to the old environment.
- **Immutable deployment**: Immutable deployment ensures consistency and reliability, especially in cloud environments. Each deployment involves setting up new servers, guaranteeing a predictable and stable state. This approach could benefit an application with complex dependencies, as it avoids the "configuration drift" seen in long-lived environments. This strategy requires efficient management of infrastructure resources, as it involves provisioning new servers and decommissioning old ones with each release.

In each of these strategies, it is important to assess factors such as the application's complexity, scale, user base, and the impact of potential downtime.

Modern teams often combine these deployment strategies with progressive delivery. Progressive delivery uses feature flags, canary releases, automated health checks, and rollback rules to reduce release risk. For example, an e-commerce team may release a new checkout feature to 5 percent of users, monitor payment failures and latency, and then expand the rollout only when business and technical metrics remain healthy.

Additionally, resource availability, infrastructure costs, and the application's criticality should guide the choice of deployment strategy. Regularly updating and refining the deployment approach in line with technological and organizational changes is also key to maintaining an effective deployment process.

You need to perform application testing at every step for high-quality delivery, which often requires significant effort. A DevOps pipeline can help you automate the testing process and increase the quality and frequency of feature releases. Let's learn more about continuous testing in the CI/CD pipeline.

## Implementing continuous testing in the CI/CD pipeline

DevOps is key to continually adapting to business scenarios driven by customer feedback, demand for new features, or shifts in market trends. A robust CI/CD pipeline ensures that new features and customer feedback are incorporated more quickly, enabling customers to use new features faster.

With frequent code check-ins, having a good testing strategy baked into your CI/CD pipeline ensures you close that feedback loop with quality. Continuous testing is essential in balancing the CI/CD pipeline. While adding software features rapidly is good, continuous testing ensures that the features adhere to good quality standards.

Unit tests typically form the largest layer of a testing-pyramid strategy. They run both on developers' machines and in CI pipelines, providing fast feedback at relatively low cost. An illustrative testing pyramid might contain 70 percent unit tests, 20 percent integration tests, and 10 percent end-to-end tests; these percentages describe the relative number of tests, not the allocation of testing effort, and are not universal targets. The appropriate balance depends on the application's architecture, risks, and validation needs. Defects caught through unit testing are generally easier to isolate and fix because the tests focus on small units of behavior.

The developer often performs unit tests, and once the code is ready, it is deployed for integration and system testing. These tests require their own environments and sometimes separate testing teams, which makes the testing process costlier. Once the team ensures that all intended features work as expected, the operations team needs to run performance and compliance tests. These tests need production-like environments and are costly. Also, **user acceptance testing** (**UAT**) needs a replica of production-like environments, causing more expense.

As illustrated in the following diagram, developers perform unit tests on code changes and new features in the development phase. Testing is usually done on a developer's machine after coding is complete. It is also recommended to run static code analysis on the changes and check code coverage and adherence to coding guidelines.

Smaller unit tests with no dependencies run faster. Therefore, the developer can find out quickly if the test has failed:

![Figure 14.8 – Continuous testing in CI/CD](assets/fig_14_08.png)

*Figure 14.8 – Continuous testing in CI/CD*

The build phase is the first test of integration between components and among individual components. The build phase is also an excellent time to test if the code committed by a developer breaks any existing features and to perform regression testing.

A staging environment is a mirror of the production environment. An end-to-end system test is performed at this stage (the UI, backend logic, and API are tested extensively). Performance testing measures application performance under a particular workload. Performance tests include load tests and stress tests. UAT is also performed at this stage in readiness for production deployment. Compliance testing is conducted to verify industry-specific regulatory compliance.

For example, let's assume you are integrating continuous testing into the CI/CD pipeline for a video personalization feature in an online streaming platform. When your development team commits its code changes, the CI tool, such as Jenkins, automatically initiates the build process and conducts a series of automated tests. These include unit tests to validate individual components of the personalization feature, integration tests to ensure compatibility with existing system components, and UI tests to confirm that user interaction flows smoothly. Performance tests are particularly critical in this scenario to verify that the new feature does not degrade the streaming experience. If any issues arise during these tests, the pipeline halts, allowing developers to make necessary corrections and ensuring that only thoroughly vetted code progresses to the next stages. After passing automated testing, the feature advances to a staging environment that mimics production for further testing and validation. This additional layer of scrutiny ensures the feature performs well under various scenarios and user behaviors through user acceptance testing before deployment.

### A/B testing

Often, in software development, it may be unclear which feature implementation will be most successful in the real world. An entire computer science discipline, **human-computer interaction** (**HCI**), is devoted to answering this question. While UI experts have several guidelines to help design suitable interfaces, the best choice of design can often only be determined by giving it to users and seeing whether they can use it to complete a given task.

Canary releases and A/B testing both evaluate changes in production, but serve different purposes. A canary release exposes a new application version to a small subset of production traffic before gradually expanding the rollout. Its goal is deployment safety: teams monitor indicators such as error rates, latency, and resource utilization to decide whether to continue, pause, or roll back the release.

A/B testing is a controlled experiment in which two or more variants run simultaneously for randomly assigned user groups. Teams compare predefined business or user outcome metrics, such as conversion rates or task completion, to assess the effect of a change. Unlike a canary release, its primary purpose is to evaluate which variant produces better outcomes, rather than to determine whether a deployment is operationally safe.

As shown in the following diagram, A/B testing is a methodology in which two or more versions of features are given to different sets of users. Detailed metrics on the usage of each implementation are gathered, and UI engineers examine this data to determine which implementation should be adopted going forward:

![Figure 14.9 – Traffic split for an A/B experiment](assets/fig_14_09.png)

*Figure 14.9 – Traffic split for an A/B experiment*

The preceding diagram represents an A/B testing scenario where different versions of a web application are being tested simultaneously to evaluate their performance, user engagement, or other defined metrics. Here is how the A/B testing process is depicted in this architecture:

1. **Traffic distribution**: The application load balancer plays a crucial role by directing incoming user traffic to different versions of the web application. In this scenario, the majority of the traffic (90%) is routed to the stable production version (V1.1), while the new versions under test, V1.2 and V1.3, receive a smaller fraction of the traffic, 7% and 3%, respectively.
2. **Web server fleet**: Each version of the application runs on a separate set of web servers or instances, ensuring that changes in one version do not affect the others. This isolation is essential for obtaining accurate test results. The version receiving the most traffic serves as the control group, while the other versions with changes or new features are the test groups.
3. **Database**: All versions of the application interact with the same backend database. This is common in A/B tests where the underlying data remains consistent across different user experiences. However, care must be taken to ensure database schemas and interactions are compatible across all versions to prevent errors or inconsistencies in data handling.

Before starting the experiment, define the primary outcome metric, such as conversion rate or successful task completion, along with the required sample size and analysis criteria. Compare results across groups once sufficient data has been collected to assess whether a variant improves that outcome. Monitor response times, error rates, and resource utilization as operational guardrails; unacceptable degradation may require stopping a variant even if its primary metric improves. Use the experiment's findings to decide whether to adopt a variant, refine it, or retain the existing experience.

## Using DevOps tools for CI/CD

To build a CI/CD pipeline, you need several tools. These include a code editor, a source repository, a build server, a deployment tool, and a tool to orchestrate the overall pipeline. Let's explore some popular developer tool choices for DevOps, both in the cloud and on-premises.

### Code editors and AI-assisted development environments

DevOps is a hands-on engineering practice where you write application code, scripts, infrastructure templates, pipeline definitions, policies, tests, and operational automation. You can use desktop IDEs such as Visual Studio Code and JetBrains tools, browser-based environments such as GitHub Codespaces, or cloud tools such as AWS CloudShell. The right choice depends on the languages, platforms, security requirements, and development workflows used by your organization.

Generative AI is changing the role of the code editor. Modern AI-assisted editors can understand code across multiple files, explain existing applications, generate tests, suggest infrastructure templates, run terminal commands, and help resolve build failures. Tools such as Cursor and Windsurf provide AI-native editing experiences with codebase context and agent-based workflows. Kiro provides an agentic development environment with structured specifications, steering rules, hooks, and tool integration. Replit combines a browser-based workspace with an agent that can plan, build, test, and run applications. Cursor, Windsurf, Kiro, and Replit describe these capabilities in their product documentation.

Coding agents such as Claude Code and OpenAI Codex extend this model beyond a traditional editor. They can inspect a repository, modify multiple files, execute commands, run tests, and assist with complete engineering tasks. Claude Code primarily provides an agentic coding experience through the command line and editor integrations. Codex can operate through command-line, desktop, cloud, and agent-based development workflows. Anthropic's Claude Code documentation and OpenAI's Codex overview provide current details. For example, a DevOps engineer may ask a coding agent to create a Terraform module, add a deployment pipeline, write policy checks, and generate tests. The agent can inspect the repository and propose the required changes. However, the engineer should review the resulting code, verify the execution plan, run security scans, and approve the pull request before deployment. AI-generated infrastructure code should follow the same quality and governance controls as code written by a human.

Coding agents become more useful in an enterprise when they can follow shared engineering practices and access relevant project context. Agent skills package reusable instructions, workflows, and supporting scripts for tasks such as reviewing code, running security checks, or preparing a release. Teams can version and review these skills alongside their code to make established practices repeatable across repositories. Project context helps agents apply those skills correctly. It can include repository instructions, architecture documentation, coding standards, build and test commands, and acceptance criteria. Connections to approved tools and services can provide additional context, such as issue details or API documentation, subject to access controls.

For example, a team could provide a skill for adding an API endpoint that directs the agent to follow existing authentication patterns, update the API specification, and run the required tests. Repository context supplies the project-specific conventions and commands. Skills guide behavior; permissions, sandboxing, and approval controls must separately enforce what the agent can access and execute.

In an enterprise environment, your decision should consider more than developer productivity. You should evaluate how the tool accesses source code, whether it creates a remote code index, which model providers receive context, how long prompts and code are retained, and whether administrators can enforce organizational policies. You should also review identity integration, repository permissions, network access, secrets handling, audit logging, extension controls, intellectual property protection, and data residency. Agent permissions are especially important because coding agents may read files, modify code, execute shell commands, install dependencies, connect to external tools, or create pull requests. You should apply the principle of least privilege, require approval for sensitive commands, isolate execution environments, and prevent access to production credentials. Repository rules should define coding standards, testing expectations, architecture conventions, and files that the agent must not access.

AI-assisted development can improve delivery speed, but it does not remove engineering accountability. Developers remain responsible for validating correctness, security, performance, licensing, and maintainability. As a solutions architect, you should treat the AI development environment as part of the software supply chain and integrate it with code review, automated testing, security scanning, policy-as-code checks, and controlled deployment pipelines.

### Source code management

There are multiple choices available for your source code repository. You can set up, run, and manage your Git server, where you will be responsible for everything. You can choose a managed source code platform such as GitHub, GitLab, Bitbucket, or an enterprise Git service.

You need to set up authentication and authorization for your code repository to provide access to authorized team members to read or write code. You can apply data encryption in transit and at rest. When you push changes to a remote Git repository (`git push`), Git transfers commits and associated objects to the remote repository for storage. HTTPS or SSH encrypts the data in transit; encryption at rest depends on the repository host's storage configuration. When you pull from the code repository (`git pull`), it decrypts the data and then sends it back to the caller. The user must be authenticated with the proper access level to the code repository. Data can be encrypted in transit by transmitting through encrypted network connections using HTTPS or SSH protocols.

### CI server

A CI server is also known as a build server. With teams working on multiple branches, merging back into the main branch is complicated. CI, in this scenario, plays a key role. CI server hooks provide a way to trigger builds when code is committed to the repository. Hooks, incorporated in almost every version control system, refer to custom scripts triggered by specified necessary actions in a repository. Hooks can run either on the client side or the server side.

Pull requests are common for developers to notify one another of changes and review each other's work before it is merged into common code branches. A CI server provides a web interface to review changes before adding them to the final project. If there are any problems with the proposed changes, the source code can be sent back to the developer to tweak as per the organization's coding requirements.

As shown in the following diagram, server-side hooks in combination with the CI server are used to increase the velocity of integration:

![Figure 14.10 – Automation of CI](assets/fig_14_10.png)

*Figure 14.10 – Automation of CI*

As illustrated in the preceding diagram, using `post-receive`, you can direct new branches to trigger tests on a CI server to verify that the new build integrates correctly and that all units function correctly. The developer is notified of test failures and then knows to merge their branch with the mainline only after fixing the problems. You can build from your branch, test the changes there, and get feedback on how well your changes work before deciding whether to merge your branch into the mainline.

Running integration and unit tests significantly reduces resistance when merging that branch into the mainline. Hooks can also be customized to test merges into the mainline and block any merges that do not pass. Integration is best accomplished with a CI server.

Jenkins is the most popular choice for building the CI server. As illustrated in the following diagram, you can host the Jenkins cluster in the AWS **Elastic Compute Cloud** (**EC2**) server fleet and auto-scale as per build load:

![Figure 14.11 – Auto-scaling of Jenkins CI servers](assets/fig_14_11.png)

*Figure 14.11 – Auto-scaling of Jenkins CI servers*

The diagram shows how Jenkins scales build agents according to workload. The controller assigns queued builds to an elastic pool of agents, while a scaling policy uses queue length and agent utilization to provision additional agents as demand rises and remove idle agents as demand falls. The Jenkins Controller offloads builds to the agent node instance when the agent node is overloaded. When the load goes down, the Jenkins Controller automatically terminates agent instances.

However, you have to maintain security and patch the server by yourself. For native cloud options and managed services, you can use managed code-build services such as AWS CodeBuild, eliminating the need for server administration and significantly reducing costs with a pay-as-you-go model; the service scales with demand. This allows your team to focus on pushing code while the service builds the artifacts.

While a CI server helps you build the correct version of code from a source code repository by coordinating across development team members, **code deployment** helps the team get code ready for testing and release for end-user consumption. Let's learn about code deployment in more detail.

### Code deployment

Once your build is ready, Jenkins or AWS CodePipeline can orchestrate the delivery pipeline, using a deployment service such as AWS CodeDeploy to release the application to its target environment. Configuration management tools, such as Chef and Puppet, help configure and maintain those environments, as discussed in the earlier configuration management section.

AWS CodeDeploy provides predefined and custom deployment configurations. For EC2/on-premises in-place deployments, the options are:

- **CodeDeployDefault.OneAtATime**: Updates one instance at a time. For groups containing multiple instances, a failure before the last instance fails the deployment; failure on the last instance can still result in overall success. A single-instance group requires that instance to succeed.
- **CodeDeployDefault.HalfAtATime**: Updates up to half the instances concurrently, rounding down. Overall success requires successful installation on at least half the instances, rounding up. The rollout targets the entire group rather than intentionally leaving half on the older revision.
- **CodeDeployDefault.AllAtOnce**: Attempts to update as many instances as possible simultaneously, increasing exposure to a faulty revision. Overall success requires only one successful installation, so deployment status alone does not confirm fleet-wide success.
- **Custom configuration**: Defines the minimum number or percentage of instances that must remain healthy during deployment. You can create it through the console, CLI, API, or CloudFormation. This lets you balance deployment concurrency against availability requirements.

The following diagram illustrates lifecycle events during deployment:

![Figure 14.12 – Deployment lifecycle events](assets/fig_14_12.png)

*Figure 14.12 – Deployment lifecycle events*

The deployment agent executes a deployment through a series of steps. These steps are called lifecycle events. In the preceding diagram, `DownloadBundle` and `Install` are built-in operations. The other events support custom scripts defined in the AppSpec file's `hooks` section. The agent runs these scripts automatically; they do not require manual intervention. Let's go into some detail for each of these steps:

1. **ApplicationStop**: Runs configured scripts to gracefully stop the existing application or its services when required. This hook uses the AppSpec file and scripts from the previous successful deployment, so it is skipped when deploying to an instance for the first time.
2. **DownloadBundle**: Downloads the application revision from a supported source, such as Amazon S3 or GitHub, and extracts it into a temporary directory on the instance. The revision contains the application files, deployment scripts, and AppSpec file.
3. **BeforeInstall**: Runs preparation scripts, such as backing up the current application version, decrypting files, or preparing directories before installation.
4. **Install**: Copies the application files from the temporary directory to the destinations specified in the AppSpec file's files section. Compilation and packaging with tools such as Ant or Maven belong in the earlier CI stage, allowing the same tested artifact to be promoted across environments.
5. **AfterInstall**: Runs scripts to configure the installed application, adjust file permissions, or update settings such as logging parameters before the application starts.
6. **ApplicationStart**: Runs scripts to start the application or restart services stopped during ApplicationStop.
7. **ValidateService**: Runs validation scripts to confirm that the deployed application operates correctly. These can include health checks, smoke tests, and focused integration tests. A failed validation script causes deployment to that instance to fail.

Deployment success and failure notifications are configured separately through CodeDeploy triggers that publish to Amazon SNS, or through Amazon EventBridge rules that route deployment state-change events to notification targets. They are not automatic actions of the `ApplicationStart` or `ValidateService` hooks. (CodeDeploy SNS triggers, CodeDeploy EventBridge events: [https://docs.aws.amazon.com/eventbridge/latest/ref/events-ref-codedeploy.html](https://docs.aws.amazon.com/eventbridge/latest/ref/events-ref-codedeploy.html)).

You have learned about various code deployment strategies and steps as independent components. However, you must stitch all the DevOps steps together to set up an automated CI/CD pipeline. Let's learn more about the **code pipeline**, which can help you build an end-to-end CI/CD pipeline.

### Code pipeline

A code pipeline orchestrates the stages required to achieve CD. The entire software release process is fully automated in CD, including building and deploying to production. Over time, with experiments, you can set up a mature CI/CD pipeline. The path to the production launch is automated, thus enabling the rapid deployment of features and immediate customer feedback. You can use cloud-native managed services, such as AWS CodePipeline, to orchestrate the overall code pipeline, or use a Jenkins server.

The code pipeline enables you to add actions to stages in your CI/CD pipeline. Each action can be associated with a provider that executes the action. The code pipeline action categories and examples of providers are as follows:

- **Source:** Your application code should be stored in a central repository with version control. Common choices include GitHub, GitLab, Bitbucket, enterprise Git platforms, and approved cloud provider integrations.
- **Build**: The build tool pulls code from the source code repository and creates an application binary package. Some of the popular build tools are AWS CodeBuild, Jenkins, SonarQube CI, and so on. Once the build is completed, you can store binaries in an artifact repository such as JFrog.
- **Deploy**: The deployment tool helps you to deploy application binaries on the server. Some popular deployment tools are AWS Elastic Beanstalk, AWS CodeDeploy, Chef, Puppet, Jenkins, and so on.
- **Test**: Automated testing tools help you to complete and perform post-deployment validation. Some popular test-validating tools are Jenkins, BlazeMeter, Ghost Inspector, etc.
- **Invoke**: You can use an event-based script to invoke activities such as backup and alert. Any scripting language, such as a shell script, PowerShell, and Python, can be used to invoke various customized activities.
- **Approval**: This is an essential step in CD. You can either request manual approval via an automated email trigger or automate approval using tools.

In this section, you learned about various DevOps tools to manage the **software development lifecycle** (**SDLC**), such as a code editor, a repository, and build, test, and deployment tools. The other tools you need to integrate into DevOps pipelines are continuous logging, continuous monitoring, and operations handling, which you learned in *Chapter 12*, *Operational Excellence Considerations*. Let's learn more about best practices and anti-patterns.

## Implementing DevOps best practices

While building a CI/CD pipeline, consider your need to create a project and add team members to it. The project dashboard provides visibility into the code flow through the deployment pipeline, monitors builds, triggers alerts, and tracks application activities.

The following diagram illustrates a well-defined DevOps pipeline:

![Figure 14.13 – CI/CD workflow best practices](assets/fig_14_13.png)

*Figure 14.13 – CI/CD workflow best practices*

Consider the following points while designing the pipeline:

- **The number of stages**: This can include development, integration, system, user acceptance, and production. Some organizations also include dev, alpha, beta, and release stages.
- **Types of tests in each stage**: Each stage can have multiple types of tests, such as unit tests, integration tests, system tests, UATs, smoke tests, load tests, and A/B tests at the production stage.
- **The sequence of a test**: Test cases can be run in parallel or in sequence.
- **Monitoring and reporting**: Monitor system defects and failures and send notifications as failures occur.
- **Infrastructure provisioning**: Methods to provision infrastructure for each stage.
- **Rollback**: Define a rollback strategy to revert to the previous version if required.

Having a system that requires manual intervention where it is avoidable slows down your process. So, automating your process using CD will accelerate it.

Another common anti-pattern is keeping configuration values for a build in code or even having developers use different tools in their build processes, leading to inconsistent builds across developers. It takes considerable time and effort to troubleshoot why particular builds work in one environment rather than in others. To overcome this, it is better to store build configurations outside of code. Externalizing these configurations to tools that keep them consistent between builds enables better automation and allows your process to scale much more quickly. Not using a CD process can lead to last-minute, middle-of-the-night rushes to get a build to work. Design your CD process to fail fast, reducing the likelihood of last-minute surprises.

Externalizing environment-specific configurations helps maintain consistency and scalability across builds. Some tools and services that facilitate this abstraction include:

- **AWS Systems Manager Parameter Store**: Provides secure, hierarchical storage for configuration data management and secrets management. You can store data such as passwords, database strings, and license codes as parameter values.
- **ConfigMaps and Secrets in Kubernetes**: Kubernetes objects that allow you to separate configuration artifacts from image content to keep containerized applications portable.
- **Docker Swarm secrets**: Used to manage sensitive data with Docker containers, offering a way to transmit and store secrets within the Swarm cluster securely.
- **Consul by HashiCorp**: A service networking solution to automate network configurations with distributed key-value stores.

These tools help you manage your configurations and secrets outside of your application code and templates, making it easier to manage and rotate them securely without redeploying or changing the application.

Use KPIs to measure the impact of CI/CD within your DevOps framework:

- Deployment frequency, which signals how often updates reach production, reflecting the agility of your release process
- Lead time for changes, which shows the duration from code commitment to live deployment, with shorter spans indicating a more efficient development cycle
- Change failure rate, which identifies the proportion of deployments causing failures, with a lower rate denoting better deployment stability
- **Mean time to recovery** (**MTTR**), which measures the average recovery duration from a failure, with quicker recoveries exemplifying a team's effective incident management
- Automated test pass rate, which highlights the reliability of your code through the success rate of automated tests in each CI/CD cycle

AI-assisted DevOps can improve developer productivity, but it should be governed like any other engineering tool. Teams may use AI assistants to draft tests, summarize build failures, explain infrastructure changes, or generate runbook updates. However, production pipelines should still depend on deterministic tests, code review, security scans, policy checks, and human approval for high-risk changes. You should not allow generated code, generated infrastructure templates, or generated deployment instructions to bypass the normal review process.

The twelve-factor methodology can be used to apply architecture best practices at each step of application development, as recommended by The Twelve-Factor App ([https://12factor.net/](https://12factor.net/)), which enterprises adopt for the end-to-end development and delivery of web applications. This applies to all coding platforms regardless of programming languages. Nowadays, most applications are built as web apps and run on cloud platforms. Let's learn how to build end-to-end DevOps and security automation in the cloud.

## Building DevOps and DevSecOps in the cloud

As you have learned in previous sections, building a CI/CD pipeline requires multiple tools, and adding security automation on top of that increases the complexity. Integrating a range of tools and consolidating vulnerability assessment results from the ground up can be complex. A public cloud provider such as AWS offers the adaptability required to construct DevSecOps pipelines. This includes the straightforward integration of both cloud-native and third-party tools, as well as the capability to aggregate security findings effectively.

DevSecOps pipeline architecture covers CI/CD practices, including SCA, SAST, and DAST tools:

- **SCA** tools analyze open-source components in your application to identify known vulnerabilities, licensing issues, and outdated libraries. They can automate the process of checking for updates and security patches, making it easier to manage your application's dependencies.
- **SAST** tools are designed to analyze source code or compiled versions of code to detect security vulnerabilities. They can identify issues such as input validation errors, insecure dependencies, and potential backdoors without executing the code.
- **DAST** tools assess running applications for vulnerabilities. Unlike SAST tools that analyze static code, DAST tools interact with the application from the outside, performing black-box testing to detect issues such as SQL injection, cross-site scripting, and authentication problems.

Integrating these tools into a CI/CD pipeline enables continuous, automated security testing, allowing teams to detect and resolve security issues promptly and improve the overall security posture of their applications.

The following diagram visualizes the concepts of security automation in the pipeline:

![Figure 14.14 – DevSecOps CI/CD pipeline architecture in the AWS cloud](assets/fig_14_14.png)

*Figure 14.14 – DevSecOps CI/CD pipeline architecture in the AWS cloud*

The preceding diagram shows that the CI/CD pipeline is triggered when a developer commits code to code-commit or another approved source repository. An event can start AWS CodePipeline either directly via source integration or via an event-driven service such as Amazon EventBridge. AWS CodePipeline orchestrates the CI/CD workflow, AWS CodeBuild compiles and tests the build, and build artifacts can be stored in AWS CodeArtifact or another approved artifact repository. For scanning tools, CodeBuild can retrieve required tokens and configuration from AWS Systems Manager Parameter Store or AWS Secrets Manager.

Once the deployment is completed, CodeBuild initiates DAST. If this process uncovers any vulnerabilities, CodeBuild triggers a Lambda function. This function then logs the security findings in AWS Security Hub. If DAST finds no security issues, the build can advance for approval, and the pipeline notifies the approver for action to push the build into the production AWS ECS environment. During the CI/CD pipeline run, AWS CloudWatch monitors all changes and sends email notifications to DevOps and the dev team via SNS.

AWS **CloudTrail** tracks any critical changes, such as pipeline updates, deletions, and creation, and sends notifications to the DevOps team for audit purposes. Further, AWS **Config** tracks all configuration changes.

In DevSecOps, securing the CI/CD pipeline is achieved through AWS **Identity and Access Management** (**IAM**) roles, which restrict access strictly to the necessary resources. Encryption and **Secure Sockets Layer** (**SSL**) are employed to protect pipeline data both at rest and in transit. Sensitive details such as API tokens and passwords are securely stored in the AWS Parameter Store.

Centralizing security findings in AWS Security Hub facilitates the automation of remediation processes. Depending on the nature of the security issue, a Lambda function can be triggered to perform the necessary remediation. For instance, if an SSH port is inadvertently exposed, the system can automatically restrict access to the server from the internet. This automation relieves the burden on DevOps and security teams, allowing them to address vulnerabilities from a single tool rather than managing multiple dashboards.

Addressing security threats early in the application development lifecycle can significantly reduce the cost of making changes to the application. Automating this process can further expedite the delivery of these changes, making a DevSecOps pipeline an essential component for successful application development.

DevOps integrates culture, practices, and tools to merge application development with operations, enabling rapid delivery of new application features. DevSecOps extends this by weaving security into the DevOps process, ensuring that secure and compliant application changes are delivered swiftly and operations are consistently automated. This integration is key to maintaining a secure, efficient, and resilient application development environment.

## DevOps for generative AI and agentic AI applications

Generative AI and agentic AI applications require the same DevOps discipline as traditional applications, but the number of release artifacts is much broader. You are not only releasing application code and infrastructure. You may also release prompts, agent instructions, policies, retrieval configurations, knowledge sources, embedding models, tool schemas, agent skills, workflow definitions, evaluation datasets, model routing rules, and approval thresholds.

A change to any one of these artifacts can affect the application without changing its source code. A new prompt may improve response quality but increase token usage. A changed retrieval configuration may reduce latency but exclude important evidence. A new tool schema may cause the agent to submit invalid requests. A model update may change reasoning behavior, while a policy change may alter which actions require human approval. Your delivery process must therefore manage both software behavior and AI behavior.

Traditional DevOps pipelines mainly answer whether the application can be built, tested, deployed, and operated. A DevOps pipeline for agentic AI must answer additional questions. Does the application retrieve the correct information? Does the agent select the right tool? Are tool inputs valid? Does the workflow stop when evidence is missing? Are high-risk actions sent for approval? Can the team explain the outcome? These questions require **behavioral evaluation** in addition to conventional software testing.

### Extending DevOps beyond application code

The source repository should contain or reference every artifact that influences application behavior. This includes application code, infrastructure templates, prompt templates, policy files, agent skills, tool contracts, workflow definitions, model configuration, retrieval settings, and evaluation scenarios. Sensitive values such as credentials and API keys should remain in an approved secrets service rather than being stored in Git.

You should assign a version to each artifact and create a release manifest that records which versions were deployed together. For example, a release manifest may identify the application version, prompt version, policy version, workflow version, retrieval index version, tool schema version, model identifier, and evaluation suite used for approval. This information becomes important when the team needs to explain why the agent behaved differently after a release.

You should also classify changes according to risk. A wording correction in a user interface may require standard testing. A prompt change that affects response tone may need quality evaluation. Any change to a refund approval threshold, a production tool permission, or a **memory retention policy** should require a security review and business approval. This risk-based approach prevents every change from following an unnecessarily heavy process while maintaining control over high-impact changes.

### Agentic AI delivery pipeline

An Agentic AI delivery pipeline integrates software engineering, model configuration, knowledge management, tool integration, policy enforcement, and operational evaluation into a single controlled release process. Unlike a traditional pipeline, it must manage every artifact that can change agent behavior, including prompts, policies, agent skills, tool schemas, evaluation scenarios, model routing rules, and infrastructure definitions. The following diagram shows the main stages and governance controls required to move these artifacts safely from development to production.

![Figure 14.15 – Agentic AI DevOps pipeline](assets/fig_14_15.png)

*Figure 14.15 – Agentic AI DevOps pipeline*

As shown in the preceding diagram, the process begins with source artifacts that are stored and versioned together. The build stage packages the application and agent configuration, while the validation stage tests code, retrieval quality, tool behavior, safety rules, and business outcomes. After the release passes its policy and approval gates, it moves through controlled deployment methods such as shadow, canary, or blue-green deployment.

Governance controls apply throughout the pipeline rather than at only one stage. Identity, secrets, policies, audit evidence, risk controls, and cost guardrails help prevent unsafe or unauthorized releases. After deployment, the team observes task outcomes, operational performance, policy violations, and human feedback. This evidence feeds back into the feedback loop and becomes the basis for improving prompts, retrieval, tools, policies, workflows, and regression tests in the next release.

After the release passes the required checks, the deployment stage promotes it through a series of controlled environments. Canary, blue-green, shadow, or approval-gated deployment methods reduce the effect of unexpected behavior. Production telemetry and human feedback then feed back into the development process. Teams use this evidence to improve prompts, retrieval, tools, policies, workflows, and evaluation tests through another controlled release.

### Continuous integration for agentic systems

Continuous integration should validate both deterministic and probabilistic components. Deterministic components include application logic, API schemas, infrastructure templates, workflow transitions, access-control rules, and data validation. You can test these components using unit tests, integration tests, schema validation, policy-as-code checks, and security scanning.

Probabilistic components require evaluation rather than only pass-or-fail testing. The same model can produce slightly different responses for similar inputs. You should therefore evaluate whether the output satisfies defined quality criteria. These criteria may include factual accuracy, use of evidence, policy compliance, task completion, response clarity, and correct use of tools.

For example, consider an e-commerce refund agent. A CI pipeline should verify that the agent retrieves the current return policy, checks the correct order, identifies missing information, and routes high-value refunds for approval. The test should not require the same wording every time. It should verify that the response reaches the correct decision, uses approved evidence, and does not perform an unauthorized action.

You should maintain a representative evaluation dataset containing common cases, edge cases, historical failures, and high-risk scenarios. When a production incident or incorrect decision occurs, add a sanitized version of that case to the regression suite. This prevents the same failure from returning in a later release.

Model-based evaluators can help assess large numbers of responses, but they should not become the only source of quality assurance. Calibrate automated evaluators against human reviewers and use deterministic checks wherever possible. A schema validator is more reliable than a model for confirming that a required field exists. Human reviewers should remain involved when quality, safety, regulatory requirements, or customer impact require judgment.

### Managing prompts, models, and agent instructions

Prompts and agent instructions should be treated as versioned software artifacts. Store them in version control, review changes, test them against evaluation scenarios, and record which version is active in each environment. Avoid editing a production prompt directly through an administrative console without creating a corresponding source-control record.

Model configuration also belongs in the release process. Record the model identifier, inference settings, context limits, tool configuration, and routing rules used by the application. When you introduce a new model or change the routing policy, rerun the full evaluation suite. A model that performs well for summarization may behave differently when planning tasks or calling tools.

A useful practice is to separate model selection from application logic through a **model gateway**. The gateway can route simple tasks to a faster model and complex tasks to a more capable model. However, routing rules must be tested and versioned. An incorrect routing rule can reduce quality, increase latency, or change cost even when the application code remains unchanged.

### Releasing retrieval and knowledge changes

Retrieval-augmented generation introduces a separate knowledge release process. The application response can change when you update source documents, metadata, chunking rules, embedding models, ranking logic, or access filters. You should not treat retrieval indexes as unmanaged background data.

Version the source corpus and record when documents were added, changed, or removed. Test whether users can retrieve the correct content and whether permission filters prevent access to restricted information. Retrieval evaluation should measure whether the correct sources appear, whether important evidence is ranked highly, and whether stale or unauthorized content is excluded.

For example, when the e-commerce company updates its refund policy, the pipeline can build a new index in a staging environment and run policy questions against it. The tests should confirm that the agent uses the updated return period, handles exceptions correctly, and no longer cites the previous policy. The new index should be promoted only after the evaluation passes.

You should maintain a way to restore the earlier knowledge version. Rebuilding a large index during an incident may take too long. Blue-green index deployment allows you to build and validate a new index while the previous version continues serving production traffic.

### Testing tools, skills, and integrations

Agentic AI becomes operational when an agent can call tools, APIs, workflows, MCP servers, or other agents. These integrations can change business state, so their contracts should be tested independently from the model.

Each tool should have a versioned schema, an owner, a permission model, a timeout, an error behavior, and an idempotency strategy. Contract tests should verify required inputs, valid outputs, authorization rules, and expected failure responses. During early pipeline stages, you can replace production tools with mocks or sandbox services so that evaluations do not create real refunds, tickets, user accounts, or infrastructure changes.

Agent skills should also be versioned and tested. A skill may contain instructions, scripts, tool permissions, and domain guidance that change how the agent completes a task. Before releasing a new skill, verify that it performs only its intended function, respects permission boundaries, and behaves correctly when a dependency is unavailable.

For multi-agent applications, test message contracts and handoffs. The receiving agent should receive the goal, evidence, task state, and unresolved questions in a consistent format. The test should confirm that duplicate messages, delayed responses, or unavailable specialist agents do not cause repeated actions or incomplete decisions.

### Continuous deployment and progressive delivery

You should promote Agentic AI releases across development, testing, staging, and production environments. Development environments support rapid experimentation, while staging environments should closely mirror production to validate identity, retrieval, tool access, workflow state, and observability. Avoid giving non-production agents unrestricted access to production systems. Use synthetic or masked data, sandbox APIs, and isolated tool environments. When production-like data is required, apply the same privacy, retention, and access controls used by the production system.

Progressive delivery helps you reduce risk. In shadow mode, the new agent processes production-like requests but does not return responses or execute actions. The team compares its recommendations with the active version. In a canary deployment, a small percentage of low-risk requests go to the new version while the team monitors quality and operational metrics.

For a refund agent, the company may first deploy the new version in recommendation-only mode. Support employees review its proposed decisions without allowing it to submit refunds. After the evaluation shows acceptable quality, the company may allow automatic handling of low-value cases while retaining human approval for exceptions. This gradually increases autonomy based on production evidence.

### Monitoring complete agent workflows

Traditional application monitoring focuses on availability, error rate, latency, and infrastructure health. These metrics remain important, but they do not show whether an agent completed the business task correctly.

You should trace the complete workflow from the user goal to the outcome. The trace may include the workflow identifier, prompt version, model selection, retrieval query, source references, tool calls, approval decisions, retries, policy checks, final response, and business outcome. Protect sensitive data by masking or excluding unnecessary prompt content, personal information, credentials, and confidential tool responses.

Useful measures include task success rate, retrieval quality, tool-call failure rate, escalation rate, approval delay, policy violations, model latency, task completion time, cost per completed task, and human override rate. You should examine these measures by release version so the team can determine whether a prompt, model, policy, retrieval, or tool change caused a regression.

A technically successful workflow may still produce the wrong business result. For example, the agent may return a well-written response but fail to create the requested support case.

Operational monitoring should verify the final system state rather than relying only on the agent's statement that the action succeeded.

### Rollback and recovery

Rollback for an Agentic AI application is more complex than restoring an earlier application binary. You may need to restore the application version, prompts, policies, model routing, workflow definitions, tool schemas, and retrieval index as a compatible set. This is why the release manifest is important.

You should define rollback triggers before deployment. These may include reduced task success, increased policy violations, excessive escalation, higher latency, tool-call failures, or unexpected costs. Automated rollback may be appropriate for clear technical failures. Human approval may be required when the evidence involves business quality or customer impact.

A rollback cannot reverse every action an agent has already taken. If the agent has issued a refund, sent a message, changed a user account, or modified production infrastructure, then restoring the previous software version does not undo those actions. You need idempotency keys, checkpoints, compensation workflows, and human review for irreversible actions.

For example, if a new refund workflow introduces duplicate requests, the deployment pipeline can revert to the previous version. The operations team must still identify which refund actions were submitted and determine whether compensation is required. The **audit trail** should provide enough evidence to complete this recovery.

### Production feedback and continuous improvement

A mature DevOps process uses production evidence to improve future releases. For Agentic AI, relevant feedback includes failed tasks, human corrections, user complaints, policy violations, repeated escalations, retrieval misses, tool failures, high-cost workflows, and evaluation results.

Do not allow an agent to update its own production prompts, policies, tools, or memory rules without control. Production feedback should enter a managed improvement process. A team reviews the evidence, proposes a change, updates the evaluation suite, and promotes the improvement through the normal pipeline.

For example, if support employees repeatedly correct the agent's misinterpretations of partial deliveries, the team should add representative partial-delivery cases to the evaluation dataset. It can then improve the retrieval content, prompt, tool contract, or workflow and verify the change before deployment.

### DevSecOps and software supply chain controls

**AI** development artifacts are part of the software supply chain. You should scan application dependencies, container images, infrastructure templates, tool adapters, agent skills, plugins, and MCP servers. Verify the origin of models, datasets, and third-party components, and record approved versions.

Apply least privilege to pipeline identities and agent execution environments. A build pipeline should not automatically receive production tool credentials. An agent used for development should not be able to deploy directly to production unless the organization has explicitly designed and approved that workflow.

AI coding assistants can help generate code, tests, and pipeline configurations, but their output should follow the same review and validation process as human-written code. The author may be an engineer or an AI agent, but the organization remains responsible for the security, quality, licensing, and operation of the released software.

## Summary

As you learned in this chapter, DevOps combines culture, automation, architectural discipline, and operational feedback to help teams deliver software faster and more reliably. You learned about CI/CD, continuous monitoring, IaC, configuration management, platform engineering, GitOps, and modern delivery practices that help teams standardize releases while still moving quickly.

You also learned how DevSecOps adds security controls throughout the pipeline, including code scanning, dependency analysis, artifact integrity checks, secrets management, and policy checks. You reviewed deployment strategies such as in-place, rolling, blue-green, red-black, immutable, canary, and progressive delivery. You also learned how continuous testing and A/B testing help you improve quality and validate user experience with evidence.

Finally, you learned how DevOps changes for Generative AI and Agentic AI applications. In these systems, the pipeline must manage prompts, policies, retrieval configuration, tool schemas, evaluations, workflow definitions, and model routing rules in addition to application code and infrastructure. As a solutions architect, you should design the delivery process so that every production change is versioned, tested, observable, reversible, and governed.

In the next chapter, you will move from software delivery practices to data engineering for solution architecture. You will learn how organizations collect, process, store, and consume data to generate business insight and support modern application workloads.

