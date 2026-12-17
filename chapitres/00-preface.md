# Preface

*Solutions Architect's Handbook* guides you from business requirements and architecture design to the operation of cloud-native and AI-enabled enterprise systems. It covers cloud migration, reusable design patterns, security, reliability, performance, cost, and operational excellence, as well as DevOps, data engineering, modernization, and the skills architects use to document and communicate their decisions.

As enterprises put AI applications into production, solutions architects work with **forward-deployed engineers** (**FDEs**) and customer teams to implement architectural decisions. FDEs work within the customer's environment, where they can integrate applications with existing data, workflows, and security controls, test how well the solution works, and measure its business value.

A generative AI application brings together model inference, identity, data access, evaluation, monitoring, cost control, and human review. An agentic AI application can also plan tasks, maintain workflow state, use approved tools, and coordinate actions across enterprise systems. The architecture must account for probabilistic model behavior while enforcing deterministic controls and keeping people accountable for consequential decisions.

Choose the simplest architecture that meets the business, security, performance, reliability, and operational requirements. Depending on the use case, that may mean microservices, event-driven architecture, serverless computing, deterministic workflows, an AI agent, or a combination of these approaches.

## What's new in the fourth edition

The fourth edition introduces dedicated chapters on generative and agentic AI architectures, agentic AI design principles, and agentic AI application patterns. You will learn how foundation models fit into enterprise applications and how to design for autonomy, memory, tool use, orchestration, multi-agent collaboration, evaluation, and human approval.

The existing chapters show how established practices for performance, security, reliability, operations, cost optimization, DevOps, data engineering, cloud migration, modernization, and architecture documentation apply to AI-enabled systems.

Updated examples cover **retrieval-augmented generation** (**RAG**), agent skills, tool gateways, memory and workflow state, evaluation, **Model Context Protocol** (**MCP**), **Agent2Agent** (**A2A**) communication, and human approval for consequential actions.

The edition also updates its coverage of cloud-native and hybrid architectures, serverless computing, platform engineering, migration, and modernization. The modernization chapter shows how agentic AI can help teams discover dependencies, recover business rules, and validate changes to legacy systems.

## Who this book is for

This book is for software developers, systems engineers, DevOps engineers, AI and machine learning engineers, forward-deployed engineers, architects, and technical leaders who want to become solutions architects or strengthen their architecture skills. Practicing architects can use it to deepen their understanding of cloud-native systems, generative and agentic AI, modernization, and enterprise governance.

## What this book covers

The book opens with the role of a solutions architect, an introduction to generative and agentic AI architectures, and the principles that connect business requirements to design decisions.

The following chapters cover cloud migration, design patterns, and the qualities you need to design and operate reliable enterprise systems. The final chapters focus on data engineering, legacy modernization, architecture documentation, and the communication and leadership skills you need to deliver a solution.

*Chapter 1*, *Solutions Architects in Organizations*, introduces the role and responsibilities of a solutions architect and explains how the role works across business and technical teams. You will also learn how solutions architects and forward-deployed engineers work together to design and deliver customer solutions.

*Chapter 2*, *Understanding Generative AI and Agentic AI Architectures*, explains foundation models, generative AI, agentic AI, and the components required to build enterprise AI applications. You will learn when to use deterministic automation, a generative AI application, an AI agent, or a combination of these approaches.

*Chapter 3*, *Principles of Solution Architecture Design*, shows you how to translate business goals and requirements into a clear technical direction. You will learn how architecture objectives, constraints, dependencies, quality attributes, and trade-offs influence the final solution.

*Chapter 4*, *Principles of Agentic AI Architecture Design*, introduces the principles that guide the design of enterprise agentic AI systems. You will learn how to define autonomy boundaries and design modular agents, memory, orchestration, reasoning, governance, safety controls, and human approval.

*Chapter 5*, *Cloud Migration and Hybrid Cloud Architecture Design*, explains public, private, hybrid, and cloud-native deployment models and helps you choose an appropriate migration strategy. You will also learn how generative AI and agentic AI can support application discovery, assessment, modernization, and migration planning.

*Chapter 6*, *Solution Architecture Design Patterns*, builds your foundation in reusable architecture patterns for applications, integration, data, caching, communication, and resilience. You will learn how to select patterns based on business requirements and apply them to both traditional and AI-enabled systems.

*Chapter 7*, *Cloud-Native Architecture Design Patterns*, examines microservices, containers, serverless computing, event-driven architecture, service communication, and distributed application patterns. You will learn how these patterns improve scalability and delivery speed while introducing new security, reliability, and operational considerations.

*Chapter 8*, *Agentic AI Application Design Patterns*, explains how to design production-ready agentic AI applications using single-agent, workflow orchestration, multi-agent coordination, memory, tool integration, and deployment patterns. You will also learn how to govern actions, evaluate outcomes, and maintain human accountability.

*Chapter 9*, *Performance Considerations*, shows you how to evaluate latency, throughput, concurrency, caching, compute, storage, databases, and network performance. It also explains how retrieval, foundation model calls, tool use, agent loops, and multi-agent coordination affect response and task completion times.

*Chapter 10*, *Security Considerations*, covers identity, access control, application security, API protection, data security, zero trust, and cryptographic agility. You will also learn how to secure prompts, retrieval, memory, tools, skills, agents, and human approval workflows in generative AI and agentic AI systems.

*Chapter 11*, *Architectural Reliability Considerations*, explains how to design systems for availability, fault isolation, recovery, redundancy, and disaster recovery. You will learn how checkpoints, durable workflow state, idempotency, failover, and controlled retries help agentic AI workflows complete reliably.

*Chapter 12*, *Operational Excellence Considerations*, covers automation, monitoring, observability, incident response, root cause analysis, CloudOps, and AIOps. You will learn how to operate complete agent workflows by monitoring retrieval, model calls, tools, approvals, state transitions, and business outcomes.

*Chapter 13*, *Cost Considerations*, explains total cost of ownership, budgeting, forecasting, cost allocation, cloud cost controls, and continuous optimization. It also examines token usage, context size, model routing, caching, tool calls, agent loops, and self-hosted inference as cost drivers for agentic AI applications.

*Chapter 14*, *DevOps and Solution Architecture Framework*, covers continuous integration and delivery, infrastructure as code, platform engineering, GitOps, DevSecOps, and deployment strategies. You will learn how to version, test, release, observe, and roll back application code and agentic AI artifacts through governed delivery pipelines.

*Chapter 15*, *Data Engineering for Solution Architecture*, explains data ingestion, storage, processing, analytics, data lakes, lakehouses, data mesh, and streaming architectures. You will also learn how vector indexes, metadata, permissions, data quality, and governance provide trusted context for generative AI and agentic AI applications.

*Chapter 16*, *Architecting and Modernizing Legacy Systems with Agentic AI*, helps you assess legacy applications and select appropriate modernization strategies, including rehosting, replatforming, refactoring, replacing, and reimagining. You will learn how agentic AI can help teams discover dependencies, extract business rules, design and test changes, and gather evidence for modernization decisions.

*Chapter 17*, *Solution Architecture Document*, shows you how to structure, review, approve, maintain, and govern a Solution Architecture Document. You will also learn how AI can assist with drafting and traceability while architects and stakeholders retain ownership of decisions and approvals.

*Chapter 18*, *Learning Soft Skills to Become a Better Solutions Architect*, develops the communication, collaboration, leadership, and stakeholder-management skills needed to succeed as a solutions architect. You will learn how listening, adaptability, ownership, design thinking, mentoring, and continuous learning improve architecture outcomes.

## To get the most out of this book

A basic understanding of software development and familiarity with a public cloud platform will help you follow the examples. Familiarity with AWS is useful for the AWS-based examples. You can follow the architecture patterns and design trade-offs without knowing a specific programming language or framework.

### Download the color images

We also provide a PDF file that has color images of the screenshots/diagrams used in this book. You can download it here: [https://packt.link/gbp/9781806114139](https://packt.link/gbp/9781806114139).

### Conventions used

There are a number of text conventions used throughout this book.

`CodeInText`: Indicates code words in text, database table names, folder names, filenames, file extensions, pathnames, dummy URLs, user input, and Twitter handles. For example: "You need to replace `<function-name>` with the name of your Lambda function, `<handler>` with the name of your function's handler, `<role-arn>` with the ARN of the execution role for your Lambda function, and `<namespace>` with the namespace for your CloudWatch metrics."

A block of code is set as follows:

```javascript
const AWS = require('aws-sdk');
class Order {
  constructor(orderId, customerId, orderDate, items, payment) {
    this.orderId = orderId;
    this.customerId = customerId;
    this.orderDate = orderDate;
    this.items = items;
    this.payment = payment;
  }
```

Any command-line input or output is written as follows:

```bash
aws cognito-idp create-user-pool --pool-name awsomestore-pool
```

**Bold**: Indicates a new term, an important word, or words that you see on the screen. For instance, words in menus or dialog boxes appear in the text like this. For example: "Select **System info** from the **Administration** panel."

> **Note:** Warnings or important notes appear like this.

> **Tip:** Tips and tricks appear like this.

## Free benefits with your book

This book comes with free benefits to support your learning. Activate them now for instant access (see the "*How to unlock*" section for instructions).

Here's a quick overview of what you can instantly unlock with your purchase:

![Free benefits with your book: DRM-Free PDF Version, 7-Day Packt Library Access, Next-Gen Reader Access](assets/packt_benefits.png)

### How to unlock

Scan the QR code (or go to [packtpub.com/unlock](https://packtpub.com/unlock)). Search for this book by name, confirm the edition, and then follow the steps on the page.

![QR code to unlock free book benefits at packtpub.com/unlock](assets/qr_p036_unlock.png)

*Note: Keep your invoice handy. Purchases made directly from Packt don't require one.*

## Get in touch

Feedback from our readers is always welcome.

**General feedback**: If you have questions about any aspect of this book or have any general feedback, please email us at `customercare@packt.com` and mention the book's title in the subject of your message.

**Errata**: Although we have taken every care to ensure the accuracy of our content, mistakes do happen. If you have found a mistake in this book, we would be grateful if you reported this to us. Please visit [http://www.packt.com/submit-errata](http://www.packt.com/submit-errata), click **Submit Errata**, and fill in the form.

**Piracy**: If you come across any illegal copies of our works in any form on the internet, we would be grateful if you would provide us with the location address or website name. Please contact us at `copyright@packt.com` with a link to the material.

## Stay ahead in AI-powered networking – join 15,000+ subscribers

AI is changing how networks are designed, managed, automated, and secured. The AI Network Engineer newsletter delivers focused, practical insights to help networking professionals keep pace with this shift.

Each issue explores topics such as:

- AI-assisted network automation and troubleshooting
- Agentic workflows for network operations
- MCP, network copilots, and emerging AI tools
- Guardrails for safe and reliable automation
- Real-world approaches to building AI-ready networks

Whether you are a network engineer, infrastructure professional, automation specialist, or technology leader, AI Networking helps you understand what is changing (and how to apply it) without the noise.

Scan the QR code to join for free and get weekly insights straight to your inbox:

![QR code to subscribe to The AI Network Engineer newsletter](assets/qr_p037_newsletter.png)

[https://theainetworkengineer.substack.com/](https://theainetworkengineer.substack.com/)

## Share your thoughts

Once you've read *Solutions Architect's Handbook, Fourth Edition*, we'd love to hear your thoughts! Scan the QR code below to go straight to the Amazon review page for this book and share your feedback.

![QR code to share a review on Amazon](assets/qr_p038_review.png)

[https://packt.link/r/1806114135](https://packt.link/r/1806114135)

Your review is important to us and the tech community and will help us make sure we're delivering excellent quality content.

