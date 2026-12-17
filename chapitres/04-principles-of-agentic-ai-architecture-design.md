# Chapter 4: Principles of Agentic AI Architecture Design

In *Chapter 2*, you learned about Generative AI and Agentic AI as concepts. You now start from a different place: architecture. As a solutions architect, your concern is not only whether an agent can reason or generate useful content. Your responsibility is to decide what type of agentic architecture is appropriate, how much autonomy it should receive, how it should use tools and memory, how agents should collaborate, and how the system will remain secure, observable, and governed.

Agentic AI architecture is the design of systems that can pursue goals through a controlled combination of planning, reasoning, memory, tool use, orchestration, and feedback. A production system is more than a prompt wrapped around a model. It is often a distributed application in which models work with state stores, policy services, workflow engines, APIs, evaluation services, observability pipelines, and human approval mechanisms. For example, a loan-processing agent may retrieve application documents from a secure store, check lending rules through a policy service, and call an authorized credit-check API. The workflow records each step and routes the agent's recommendation to a loan officer for review, while an audit log preserves the evidence and final decision.

The most important design decision is choosing the right type of architecture. A low-risk employee assistant may require only a grounded copilot architecture. A regulated loan-processing system may require workflow orchestration, approval gates, audit trails, and strict separation between planning and execution. A supply chain optimization platform may require multiple agents that coordinate across demand planning, procurement, logistics, and finance. You will first learn these architecture types, then develop the core principles that guide them.

However, building such systems is not straightforward. As a solutions architect, you must ensure that these intelligent agents are not only capable but also reliable, scalable, secure, and governed. Without strong architectural principles, Agentic AI systems can become unpredictable, difficult to manage, and risky for enterprise use. This is why understanding the principles of Agentic AI architecture is critical before you start designing real-world solutions.

In this chapter, you will build a foundation for designing Agentic AI systems. You will learn how to think beyond individual models and focus on end-to-end system design. The chapter covers the following topics:

- Definition and scope of Agentic AI architecture
- Objective of Agentic AI design
- Architecture types for Agentic AI systems
- How to select the right architecture type
- Core architectural principles
- Non-functional requirements for Agentic AI
- Testing and evaluation strategy
- Operational readiness
- Agentic AI design patterns by industry
- Design trade-offs in Agentic AI systems
- Agentic AI architecture anti-patterns
- Enterprise Agentic AI platform services
- Agentic architecture for bank ledger reconciliation
- Architecture review checklist
- Deployment models for Agentic AI systems
- Operating model and team responsibilities
- Key takeaways for solutions architects

By the end of this chapter, you will have a clear understanding of how to design Agentic AI systems that are practical, scalable, and aligned with enterprise needs. You will be able to apply these principles to build intelligent systems that not only automate tasks but also deliver meaningful business outcomes.

## Definition and scope of agentic AI architecture

Agentic AI architecture describes how intelligent agents are structured and controlled inside an enterprise system. It covers the agent runtime, goal and task management, memory, retrieval, tool access, orchestration, communication, evaluation, monitoring, and governance. It also defines what the system will not do: which actions are prohibited, which decisions require human approval, which data cannot be stored, and which tools are unavailable to autonomous execution.

You should treat this chapter as guidance on application and solution architecture. It does not focus on training foundation models or prompt engineering as isolated skills. Instead, it explains how to design agentic systems for deployment in enterprise environments. The architectural lens is important because most failures in agentic systems come from weak boundaries, unclear state management, unsafe tool access, missing governance, or poor integration with business workflows.

Enterprise AI systems have evolved from predictive models and chat interfaces into systems that can take action. The first stage was insight generation: models predicted churn, classified documents, or generated summaries. The next stage was assisted execution: a model could draft an email, summarize a ticket, or suggest a next best action. Agentic systems move further by connecting reasoning to tools, memory, and workflow state.

This evolution creates an architectural shift. Traditional AI features can often be embedded inside an application as a service call. Agentic systems require a stronger operating structure because they can influence business processes over time. They may open tickets, call APIs, retrieve records, update systems, notify users, request approvals, or coordinate with other agents. You must design the architecture to manage both intelligence and action.

## Objective of agentic AI design

Before you select an architecture type for an agentic AI system, you need to understand why the system is being designed, what business problem it should solve, and how much autonomy it should receive. Agentic AI design is not only about choosing a model. It is about designing a system that can reason over context, use tools safely, follow business rules, and operate under clear governance.

The main objective of agentic AI design is to help users complete complex tasks with less manual effort while maintaining system reliability and control. In many enterprise environments, users do not need another chatbot that only answers questions. They need a system that can understand a goal, collect the right information, break work into steps, recommend or execute actions, and explain what it has done. For example, in a SaaS support platform, an agent may review a customer issue, retrieve product documentation, check incident history, prepare a response, and create a follow-up task for the engineering team.

Another objective is to improve the quality and consistency of decisions. Human teams often work with different levels of knowledge, experience, and available time. An agentic AI system can help standardize how information is gathered, how policies are checked, and how actions are recommended. In a banking scenario, an agent can support a relationship manager by summarizing customer history, checking risk indicators, and suggesting the next best action. The final decision may remain with the human, but the system reduces manual research and helps the user work from a more complete view.

### Key drivers for agentic AI adoption

Organizations consider agentic AI when work requires more than question answering or content generation. In many enterprises, the real challenge is not a lack of information. The challenge is that information is spread across many systems, teams, policies, and workflows. Agentic AI is useful when it helps users connect these pieces, reduce manual effort, and complete work more quickly and consistently. The following drivers explain why many organizations are now evaluating agentic AI as part of their enterprise architecture strategy.

- **Process complexity**: Organizations now work across customer relationship management (**CRM**), enterprise resource planning (ERP), ticketing, knowledge bases, data platforms, and workflow tools. Agentic AI can reduce this friction by connecting context, tools, and workflow steps into a guided experience.
- **Customer expectations**: Users expect faster responses, more personalized service, and fewer handoffs between teams. In e-commerce, an agent can help review shipment status, check refund policy, prepare a response, and route exceptions to the right team.
- **Scale of expert work**: Many organizations depend on specialists such as security analysts, claims reviewers, solution engineers, legal reviewers, and cloud architects. Agentic AI can assist with research, summaries, policy checks, and documentation so that experts can focus on judgment and exceptions.
- **Operational speed**: Enterprise IT teams often need to respond quickly to incidents, alerts, and service requests. An operations agent can review an alert, check recent deployments, search runbooks, identify likely causes, and recommend a remediation step.
- **Governed automation**: Organizations want automation, but they also need control. Agentic AI can support controlled automation when you define approvals, tool permissions, audit logs, and clear stop conditions.

After you understand these drivers, you can see that agentic AI adoption is not only a technology trend. It is a response to real business pressure. Organizations want faster operations, better customer experience, scalable expert support, and safer automation. As a solutions architect, you should connect each adoption driver to a clear business outcome and a clear control model. This helps you design agentic AI systems that are useful in practice and manageable in production.

As discussed in *Chapter 2*, *Understanding Generative AI and Agentic AI Architectures*, you should not use Agentic AI when a simpler approach meets the need. A deterministic rule engine is better for stable, explicit rules such as form validation or tax calculation. For a single prediction from structured data, such as daily demand forecasting, a traditional machine learning model may be easier to test, operate, and govern.

### Design philosophy of agentic AI

The design philosophy of agentic AI should be practical and controlled. You should not design the system as if autonomy is always the goal. In many cases, the best design is not a fully autonomous agent. The best design is the level of autonomy that fits the business risk. A low-risk internal knowledge assistant may only need retrieval and summarization. A customer service agent may need access to tools with approval rules. A finance or healthcare agent may require strict human review before any irreversible action is taken.

You should design agentic AI systems with clear boundaries. The system should know what it is allowed to do, what it is not allowed to do, and when it must stop. These boundaries should be implemented through policies, approval workflows, tool permissions, data access rules, and audit logging. This is especially important when the agent can act via APIs or workflow engines. A tool-using agent that can read customer records is very different from an agent that can change a billing plan or issue a refund.

You should also ground the system in a reliable context. Agentic AI systems become more useful when they can retrieve current information from approved sources, such as product documentation, enterprise knowledge bases, customer records, policy documents, and operational runbooks. However, retrieval must be designed carefully. You need to consider data freshness, access control, source quality, and how the agent explains the information it used.

A strong design philosophy also includes observability and continuous improvement. You should be able to monitor what the agent is doing, which tools it is calling, what information it retrieves, how long each step takes, and where failures occur. This helps you improve accuracy, reduce cost, and detect unsafe behavior. In production systems, agentic AI should be treated like any other enterprise workload. It needs monitoring, incident response, rollback options, security review, and regular evaluation.

As a solutions architect, your role is to balance business value with control. You need to help the organization move faster without creating unmanaged risk. When you define the objectives, understand the adoption drivers, and apply a practical design philosophy, you create a stronger foundation for selecting the right architectural pattern and building systems that operate safely in real enterprise environments.

### Designing for gradual autonomy

Agentic AI architecture should support gradual autonomy. Most systems should begin as assistive or supervised designs. The system recommends, summarizes, drafts, and prepares actions while humans remain in control. After the system demonstrates reliable quality and safe behavior, the architecture can automate low-risk steps. Over time, the system may receive more autonomy within defined boundaries.

Gradual autonomy reduces organizational risk. It allows the team to collect real workflow data, evaluate failure modes, improve retrieval, tune policy checks, and build user trust. It also helps business leaders see which tasks are appropriate for automation and which tasks should remain human-owned. You should design the architecture to make autonomy configurable by task type, risk tier, user role, and confidence level. Let's begin with the types of agentic AI architecture.

## Architecture types for agentic AI systems

The architecture type is the first design choice. It determines the level of autonomy, the role of humans, the placement of workflow state, the way tools are exposed, and the strength of governance required. Choosing too simple an architecture can make the system unreliable. Choosing too complex an architecture can increase cost and delay without adding value. The following diagram shows the evolution of the Agentic AI architecture from simpler to more complex.

![Figure 4.1 – Architecture types for agentic AI systems](assets/fig_04_01.png)

*Figure 4.1 – Architecture types for agentic AI systems*

As shown in *Figure 4.1*, you can choose from the following agentic AI architecture types:

- Assistive copilot: The AI recommends or summarizes, but the human reviews and makes the final decision.
- **Tool-using agent**: A single agent performs a focused task by calling approved tools, APIs, or enterprise systems.
- **Retrieval-augmented generation (RAG)-grounded agent**: The agent retrieves trusted information from approved sources before generating answers or recommendations.
- **Workflow-orchestrated agent**: The agent follows a defined workflow where state, approvals, and process steps are managed outside the model.
- **Planner-executor architecture**: One component breaks the goal into steps, while another component executes the approved actions.
- **Multi-agent architecture**: Multiple specialist agents collaborate to solve a complex task across different domains or responsibilities.

Before you select an Agentic AI architecture, you should first understand the nature of the business problem you are solving. Not every use case needs a complex multi-agent system. In many situations, a simple assistive copilot or a tool-using agent may be enough to improve productivity and reduce manual effort.

The following table shows common Agentic AI architecture types, their best-suited use cases, and the primary design concern to consider before using them in an enterprise system:

| **Architecture type** | **Best fit** | **Primary design concern** |
| --- | --- | --- |
| Assistive copilot | Expert productivity and review workflows | Keep humans in control and make sources visible. |
| Tool-using single agent | Narrow tasks with approved APIs or actions | Restrict tools and validate inputs before execution. |
| RAG-grounded agent | Knowledge-intensive enterprise tasks | Manage retrieval quality, freshness, and permissions. |
| Workflow-orchestrated agent | Repeatable processes with clear state transitions | Keep workflow state outside the model. |
| Planner-executor architecture | Complex tasks that require decomposition | Separate planning from execution and evaluation. |
| Multi-agent architecture | Specialist collaboration across domains | Define contracts, conflict handling, and shared state. |

*Table 4.1 – Matching agentic architecture types to enterprise needs*

As a solutions architect, you should choose the architecture type based on the required level of autonomy, workflow complexity, data sensitivity, and governance requirements. For example, if you are helping support engineers review incident logs, an assistive copilot may be sufficient. If you are automating a loan review workflow in banking, you may need a workflow-orchestrated or human-reviewed architecture in which state, approvals, and audit trails are clearly managed. The following sections examine each architecture type.

### Assistive copilot architecture

The assistive copilot architecture is the lowest-autonomy form of agentic design. The system helps a human understand information, prepare content, compare options, or recommend next steps, but it does not independently change the business state. This architecture is useful for analysts, developers, architects, support teams, legal teams, and other knowledge workers who need acceleration without delegating accountability.

The core components are a user interface, grounding or retrieval, a model service, source attribution, and feedback capture. You should design the system to make evidence visible and should preserve the user's ability to accept, edit, or reject suggestions. This architecture is often the right first step because it builds trust, generates feedback, and avoids premature autonomy.

For example, an enterprise architecture team may use a copilot to compare solution options, summarize cloud service documentation, draft a solution architecture document, and identify missing non-functional requirements. The copilot helps the architect move faster, but the architect still decides what goes into the final design. This keeps accountability with the human expert while improving productivity.

The main risk in this architecture is over-trust. Users may accept confident but incomplete answers if the system does not show sources, assumptions, and uncertainty. Therefore, the user experience should include citations, confidence cues, editable outputs, and feedback buttons. If the copilot suggests actions, those actions should remain recommendations until the architecture intentionally moves to a tool-using pattern.

### Tool-using single-agent architecture

A tool-using single-agent architecture allows one agent to call approved tools. These tools may search a knowledge base, query a database, create a ticket, send a notification, or call a business API. The agent remains narrowly scoped, but it can perform useful actions. This architecture is appropriate when the workflow is bounded and the toolset is well understood.

The central design concern is tool governance. You should design the agent so that it does not have direct, unrestricted access to systems. Tools should be exposed through typed interfaces with explicit input schemas, output schemas, authentication, authorization, rate limits, timeouts, and logging. Read-only tools should be separated from write tools, and irreversible actions should require policy checks or approval.

A useful implementation pattern is to place a tool gateway between the agent and the enterprise systems. The gateway exposes a controlled catalog of tools and enforces authentication, authorization, schema validation, rate limiting, and audit logging. The agent can request a tool call, but the platform decides whether to allow it. This keeps security and governance outside the model.

For example, a customer support agent may be allowed to retrieve order status, summarize the account history, and create a support case. It may also be allowed to issue a refund for amounts below a defined threshold if the policy engine confirms eligibility. Larger refunds, account closures, legal complaints, and fraud-related cases should be routed to human review. This is controlled autonomy in practice.

### RAG-grounded agent architecture

A retrieval-augmented agent uses enterprise knowledge to support its decisions and responses. Retrieval can improve grounding, but it does not guarantee accuracy. You must validate documents during ingestion, keep the index current, enforce permissions at retrieval time, and evaluate whether representative queries return the right evidence. Evaluate the resulting answers for factual accuracy, citation support, and policy compliance before relying on them in production.

Retrieval design is not only a search problem. As a solutions architect, you must define data domains, document ownership, freshness, confidentiality, embedding refresh strategy, metadata filters, source ranking, and citation requirements. In agentic systems, retrieval can shape actions so that poor retrieval can lead to poor decisions. Sensitive information should be filtered based on user role and task context.

A strong RAG-grounded architecture separates the knowledge ingestion pipeline from the runtime retrieval path. Ingestion handles document parsing, chunking, metadata enrichment, classification, embedding, indexing, and quality checks. Runtime retrieval handles query transformation, filtering, ranking, reranking, context assembly, and source attribution. Treating these as separate responsibilities makes the system easier to operate.

In enterprise systems, retrieval must also respect policy. A sales agent should not retrieve confidential engineering documents unless the user and task are authorized. A healthcare agent should not retrieve unrelated patient records simply because they are semantically similar. The retrieval layer should enforce identity, consent, region, data classification, and purpose of use.

### Workflow-orchestrated agent architecture

A workflow-orchestrated agent architecture uses a workflow engine or state machine to control the agent's steps. The agent may summarize, classify, reason, or recommend, but the workflow controls the state transitions. This is a strong pattern for enterprise processes such as claims processing, onboarding, incident management, procurement, and compliance review.

The key advantage is predictability. Workflow orchestration trades some agent flexibility for predictability. The workflow records which step is active, what data is required, which approvals are pending, and what happens next. The model can reason within a step, but it cannot independently change the sequence or execute an unapproved action. New paths require a workflow update, and unexpected cases may need human escalation. This architecture is often preferable in regulated environments because it supports auditability, rollback, and operational monitoring.

Workflow-orchestrated architectures are especially effective when the organization already has process definitions. For example, a vendor onboarding process may require document intake, tax validation, sanctions screening, contract review, risk approval, and ERP setup. The agent can help with extraction, summarization, validation, and exception handling, while the workflow engine remains the system of record for process state.

This pattern also reduces operational surprise. If a step fails, the workflow engine can retry, pause, escalate, or roll back according to known rules. If the model produces an uncertain classification, the workflow can route the case to manual review. The agent improves the intelligence inside the process, but the process does not become invisible.

### Planner-executor architecture

A planner-executor architecture separates goal decomposition from action execution. As shown in the following diagram, the planner analyzes the goal and produces a sequence of tasks. The executor performs approved tasks using tools or workflows. A memory component preserves context, and a critic or evaluator checks whether the plan and results are acceptable. This architecture is useful when tasks are complex enough that the system must decide what to do next.

![Figure 4.2 – Planner-executor architecture with memory, tool gateway, and evaluator](assets/fig_04_02.png)

*Figure 4.2 – Planner-executor architecture with memory, tool gateway, and evaluator*

As shown in the preceding diagram, the separation is important because planning and execution have different risk profiles. A plan can be revised cheaply. An executed action may change a customer record, trigger a payment, modify infrastructure, or notify a user. By separating these responsibilities, you can allow more freedom in planning while applying stricter controls to execution.

The planner should create an explicit plan object, not only a hidden natural-language response. The plan object may include task ID, task description, dependencies, target system, risk tier, required tools, approval requirements, expected output, and stop conditions. The executor should read this plan object and execute only approved tasks. This makes the system testable and gives operators a durable view of progress.

Planner-executor design is useful for complex tasks such as cloud migration analysis, multi-step incident investigation, contract review, and enterprise research. In each case, the agent must decide what information is needed, where to retrieve it, which tools to call, and when the result is sufficient. A critic or evaluator should review the plan before high-impact execution.

### Reflective and critic-based architecture

A reflective architecture adds an explicit review layer. The critic checks whether the answer is complete, whether the action follows policy, whether retrieved sources support the conclusion, and whether the workflow should continue. This is especially useful when the output will influence a decision or trigger an action.

The critic does not need to be another large model in every case. It can be a deterministic validation service, a rules engine, a smaller model, or a combination of checks. For example, a healthcare prior authorization agent may use a model to interpret clinical notes, but a deterministic policy service should validate coverage rules. This hybrid approach improves reliability and auditability.

The critic can operate at multiple points. A pre-execution critic checks whether a proposed action is allowed. A post-execution critic checks whether the outcome matches the goal. A quality critic checks whether the response is grounded, complete, and clear. A safety critic checks whether the output violates policy or exposes sensitive information. You can design the architecture to use different critics for different risks.

This pattern is valuable because model fluency can hide weak reasoning. A response may sound correct even when it lacks evidence or skips policy checks. A critic-based design forces the system to ask structured questions before it proceeds: Is the plan complete? Are the sources valid? Is the action allowed? Does the result satisfy the original goal?

### Multi-agent architecture

A multi-agent architecture uses specialized agents that collaborate. One agent may research context, another may assess risk, another may perform actions, and another may evaluate compliance. Multi-agent design is useful when the domain naturally contains specialist roles, or when a single large agent would become too broad and difficult to govern.

The challenge is coordination. Agents need role definitions, communication contracts, shared state, conflict resolution, and escalation paths. Without these controls, multiple agents can duplicate work, silently disagree, or produce inconsistent outputs. For most enterprises, a supervisor or hybrid orchestration pattern is safer than fully decentralized collaboration.

![Figure 4.3 – Multi-agent orchestration patterns](assets/fig_04_03.png)

*Figure 4.3 – Multi-agent orchestration patterns*

As shown in the preceding diagram, when you design a multi-agent system, you need to choose how agents will coordinate with each other. In a centralized supervisor pattern, one supervisor agent controls task assignment, decision flow, and review, providing stronger governance and easier auditability. In a hierarchical team pattern, a lead agent delegates work to domain leads and worker agents, which is useful when the workflow has clear layers of responsibility, such as business, operations, and technical teams. In a peer collaboration pattern, agents interact more freely and share context through common state and policy checks, which gives you more flexibility but also requires stronger conflict resolution, shared memory, and monitoring to prevent agents from creating inconsistent outcomes.

A multi-agent system should be designed around business capabilities, not arbitrary personas. For a banking workflow, useful agents may include document intake, fraud analysis, credit risk, compliance validation, customer communication, and human-review routing. For an IT operations workflow, useful agents may include monitoring, log analysis, dependency mapping, remediation, validation, and communications.

Shared state is critical. Each agent should not maintain its own private version of the truth. The orchestrator or shared task store should preserve the goal, plan, decisions, evidence, open questions, and current status. Agents can contribute to the shared state, but the architecture should define who can update which fields and how conflicts are resolved.

### Event-driven autonomous operations architecture

Event-driven agentic architectures respond to signals from monitoring systems, queues, event streams, or business workflows. An incident response agent may receive an alert, collect telemetry, compare similar incidents, recommend remediation, and execute low-risk recovery actions. A supply chain agent may react to delayed shipments, inventory changes, or demand spikes.

This architecture requires strong guardrails because the agent may act without a direct user prompt. Events must be filtered and prioritized. Actions should be idempotent where possible. Retry behavior, suppression windows, escalation thresholds, and rollback procedures must be defined. Observability is essential because operations teams need to understand why the system behaved as it did.

The event-driven pattern is powerful when latency matters. In a SaaS environment, a service degradation event can trigger log collection, topology lookup, recent deployment analysis, runbook retrieval, and remediation recommendation before an engineer joins the incident bridge. The system can reduce mean time to understand, even if final remediation remains human-approved.

However, event-driven autonomy can create operational noise if it reacts to every signal. You should design the architecture to include event correlation, deduplication, severity scoring, and suppression rules. It should also record why an event was ignored, escalated, or acted upon. This prevents the agentic system from becoming another noisy monitoring tool.

### Human-in-the-loop regulated architecture

Human-in-the-loop architecture is not a fallback; it is a deliberate architecture type for regulated, high-risk, or judgment-heavy workflows. The system prepares evidence, drafts recommendations, checks policy, and routes cases to human reviewers. The human can approve, reject, edit, or request more information.

This architecture is common in finance, healthcare, legal, public sector, and enterprise security. The approval interface should show the goal, task history, retrieved evidence, proposed action, risk tier, policy checks, tool calls, and model output. Human decisions should feed back into evaluation and governance processes.

Human-in-the-loop design should be ergonomic. If the review screen only shows a final recommendation, reviewers cannot make informed decisions. You should design the system to show the reasoning summary, not a hidden chain-of-thought, but a business-level explanation of evidence and policy. It should highlight uncertainty, missing information, conflicting signals, and actions already taken.

This design also creates a path to gradual autonomy. At first, every recommendation may require human approval. Over time, low-risk, high-confidence cases can be automated, while complex cases remain human-owned. You should design the architecture to support this maturity path from the beginning.

## How to select the right architecture type

The best way to choose an agentic architecture is to evaluate business risk, workflow variability, data sensitivity, tool impact, and audit requirements. A use case with low business risk and a high need for user productivity can start with an assistive copilot. A use case with repeatable state transitions should usually use workflow orchestration. A use case that requires open-ended planning may need planner-executor design, but only after the control boundaries are clear.

A common mistake is to start with a multi-agent architecture simply because it sounds advanced. Multi-agent systems are powerful, but they also create coordination, conflict resolution, and observability challenges. If a single specialist agent can solve the problem safely, use the simpler design. If the workflow naturally requires multiple domains, such as procurement, finance, risk, and logistics, then multi-agent orchestration becomes more appropriate.

| **Selection factor** | **Low-complexity choice** | **Higher-complexity choice** |
| --- | --- | --- |
| Business risk | Assistive or approval-based copilot | Human-in-the-loop regulated architecture |
| Workflow variability | Workflow-orchestrated agent | Planner-executor or multi-agent pattern |
| Need for enterprise knowledge | RAG-grounded agent | RAG plus memory and evaluator services |
| Tool impact | Read-only tool-using agent | Tool gateway with approvals and rollback |
| Cross-domain work | Single specialist agent | Supervisor-led multi-agent system |
| Audit requirement | Basic logging and source visibility | Control plane with replayable task history |

*Table 4.2 – Architecture selection matrix for agentic AI systems*

Architecture selection should also consider organizational maturity. A team that does not yet have strong API governance, observability, identity management, or incident response should avoid high-autonomy designs. Start with an architecture that exposes recommendations and collects feedback. Once the organization has stable evaluation, logging, and approval patterns in place, the design can gradually move toward controlled execution.

### Applying the right architectural patterns

In real projects, architecture types are often combined. A production system may use a copilot interface for user interaction, RAG for grounded knowledge, workflow orchestration for state control, a planner-executor pattern for complex decomposition, and a critic for evaluation. The purpose of naming the architecture types is not to force a single label. It is to help the architect deliberately choose which responsibilities belong where.

For example, consider an enterprise procurement assistant. A user may ask the system to onboard a new supplier. The copilot layer captures the request and presents progress. The RAG layer retrieves procurement policy, tax forms, security requirements, and contract templates. The workflow layer manages the onboarding stages. The planner breaks the goal into document collection, risk screening, contract review, ERP setup, and approval tasks. Specialist agents may support compliance, finance, and security review. The final approval remains human-owned.

This blended design is common in enterprise architecture. The key is to avoid accidentally mixing responsibilities. If workflow state is needed, place it in a workflow engine or task store. If retrieval is needed, design a knowledge pipeline. If tools are needed, expose them through a gateway. If agents collaborate, define contracts. If humans approve actions, design the review experience. You should design the architecture to make each responsibility visible.

### Agentic architecture building blocks

Regardless of architecture type, most Agentic AI systems share a common set of building blocks. As shown in *Figure 4.4*, these include an experience layer, a control plane, an agent runtime, knowledge and memory services, a tool and integration layer, and an operations layer. Each building block can be implemented with different products or frameworks, but the responsibilities should remain clear.

![Figure 4.4 – Common building blocks in agentic AI architecture](assets/fig_04_04.png)

*Figure 4.4 – Common building blocks in agentic AI architecture*

The preceding diagram shows the main building blocks you need when you design an Agentic AI system. You should not think of an agent as only a model or chatbot. You need multiple layers that work together. The experience layer is where users submit goals, review plans, approve actions, and provide feedback. The control plane defines what the agent is allowed to do, when it must stop, and how decisions are recorded. The agent runtime includes the planner, executor, critic, router, and model gateway that enable the system to reason and act. The knowledge and memory layer provides trusted context through vector stores, document indexes, episodic memory, summaries, and metadata. The tool and integration layer connects the agent to APIs, workflow engines, events, and enterprise systems. Finally, the operations layer helps you monitor behavior, evaluate quality, respond to incidents, manage cost, and improve the system over time. As you move from user experience to operations, you must preserve control, observability, and clear ownership across every layer.

You can design the experience layer so that users submit goals, review plans, approve actions, and provide feedback. This can be a chat interface, an embedded assistant, a workflow console, a review queue, or a notification experience. The control plane manages policies, goals, task state, approvals, and audit. The agent runtime performs planning, routing, execution, and evaluation. Knowledge and memory services provide context. The tool layer connects to enterprise systems. The operations layer monitors and improves the system.

### Architecture decision records for agentic AI

When you design an agentic AI system, you should document important architecture choices in an **architecture decision record** (**ADR**). This is useful because agentic AI systems do more than generate responses. They may retrieve enterprise knowledge, call tools, execute workflow steps, update memory, trigger business actions, or coordinate with other agents. Each of these choices can affect security, reliability, cost, compliance, and user trust.

You should start the ADR by clearly stating the business goal. This helps you explain why the agent is needed and what outcome it should support. Then you should document the architecture type, such as an assistive copilot, a RAG-grounded agent, a workflow-orchestrated agent, a planner-executor architecture, or a multi-agent system. You should also define the level of autonomy, because the design changes significantly when an agent moves from recommending an action to executing it.

You should capture the key control decisions in the same record. This includes what the agent is allowed to do, when it must stop and ask for approval, which tools it can call, what data it can retrieve, how memory is managed, and how the system will be evaluated in production. For example, in a banking use case, an agent may be allowed to summarize a loan application, but it should not approve the loan without human review and policy validation.

An ADR is not a one-time document. You should update it when models change, policies are revised, tools are added, data sources are updated, or the level of autonomy increases. This helps you keep the agentic AI architecture explainable, auditable, and easier to govern as the system moves from experimentation to production. Now let's learn about core architectural principles.

## Core architectural principles

The architecture types above explain the shape of agentic systems. The principles below explain how to design those systems responsibly. These principles apply across architecture types, but the strength of each control increases as autonomy and business impact increase.

![Figure 4.5 – Core principles mapped to architecture decisions](assets/fig_04_05.png)

*Figure 4.5 – Core principles mapped to architecture decisions*

As shown in *Figure 4.5*, these principles help you make consistent decisions about autonomy, memory, tools, orchestration, reasoning, and governance. They also help you avoid a common mistake: treating the model as the whole system. In enterprise architecture, the model is only one part of the design. You also need clear boundaries, control points, evaluation, and operational visibility.

- **Autonomy**: You define goals, action boundaries, risk tiers, stop rules, and approvals so agents do not take actions that look useful in isolation but are unsafe in the business context.
- **Modularity**: You design separate components such as planner, executor, memory, critic, tool gateway, and policy services so the system does not become one large agent that is difficult to test, replace, govern, or scale.
- **Context and memory**: You design session state, durable memory, retrieval, retention, and summarization so the system does not lose continuity or store too much sensitive information.
- **Collaboration**: You define agent roles, coordination models, contracts, and shared state so agents do not duplicate work, conflict with each other, or produce inconsistent decisions.
- **Reasoning**: You design reasoning loops, deterministic policy checks, and evaluators so fluent responses do not hide weak plans or unsupported actions.
- **Governance**: You design audit logs, accountability, transparency, bias controls, and drift controls so the organization can explain, defend, and improve autonomous behavior.

These principles provide a practical checklist for designing agentic AI systems that can operate safely in real-world business environments. As a solutions architect, you should use them to evaluate whether the system has the right level of autonomy, enough context, clear accountability, and strong operational controls. When these principles are applied together, they help you build agentic AI systems that are not only intelligent but also secure, explainable, and production-ready. Let's learn them in detail.

### Autonomy and goal alignment

Autonomy should be designed within boundaries. An agent needs a clear goal, but it also needs a defined operating envelope. As a solutions architect, you must specify what the agent may do, what it must never do, when it must stop, when it must ask for approval, and how its actions are logged. Consider the following autonomy decisions:

- **Designing agents for independent decision-making:** Independent decision-making should begin with low-risk, reversible actions. A support agent may classify a ticket or draft a reply. An operations agent may collect diagnostics or restart a non-critical worker. Higher-risk actions such as issuing refunds, changing access rights, approving loans, or modifying production infrastructure require stronger controls.
- **Task decomposition and hierarchical goal planning:** Complex goals should be decomposed into tasks that can be observed, retried, tested, and audited. Each task should have an owner, dependencies, status, inputs, outputs, and risk classification. In a hierarchical plan, a high-level goal breaks into subgoals, and subgoals break into executable tasks. This makes agent behavior easier to inspect and control.
- **Reward mechanisms and reinforcement signals:** In enterprise architecture, reward signals are typically business and governance signals rather than pure reinforcement learning ones. Examples include task success rate, human approval rate, reduced cycle time, customer satisfaction, policy pass rate, and reduction in escalations. Avoid optimizing one metric in isolation. A system optimized only for speed may skip needed checks.
- **Human-in-the-loop oversight:** Human oversight should be designed into the workflow, not bolted on after failures occur. The human reviewer should receive the evidence, plan, risk score, policy result, and proposed action. The reviewer should be able to approve, reject, edit, or request more context. That decision should become part of the system's audit and feedback history.

In practice, autonomy should always be earned through design, testing, and governance. You should start with a narrow goal, clear action boundaries, and strong human oversight. As confidence improves, you can increase autonomy in controlled steps by adding better evaluation, stronger policies, approval workflows, monitoring, and rollback options. This approach helps you avoid giving the agent more authority than the business process can safely support. For a solutions architect, the key principle is simple: the more autonomy you give to the agent, the stronger your control plane must be.

### Modularity and composability

Agentic systems should not be built as one large, opaque agent. A modular design separates concerns so that teams can test, replace, scale, and govern components independently. Modularity also reduces vendor lock-in because the planner, evaluator, memory service, and tool gateway can evolve separately. Consider the following modularity decisions:

- **Designing reusable and replaceable agent modules:** Reusable modules should have clear inputs, outputs, permissions, and evaluation criteria. A summarization agent, document extraction agent, risk-scoring agent, or remediation agent should be replaceable without changing the entire platform. This is similar to service-oriented architecture: each module owns a capability and exposes a contract.
- **Planner, executor, memory, and critic components:** The planner determines what should happen. The executor performs approved actions. Memory stores useful context and history. The critic evaluates the plan, result, and policy alignment. Keeping these components separate prevents uncontrolled execution and makes failures easier to diagnose.
- **Plug-and-play architecture for extensibility:** A plug-and-play architecture enables the addition of new tools, models, agents, and knowledge sources through governed interfaces. This does not mean unrestricted extensibility. Every new plugin or tool should be registered, classified by risk, permissioned, monitored, and tested.

Modularity helps you keep the agentic AI system easier to test, improve, and govern over time. When each component has a clear responsibility, you can change the planner, replace a model, update a tool adapter, improve memory, or strengthen policy checks without redesigning the whole system. This is especially important in enterprise environments where models, APIs, regulations, and business processes change often. As a solutions architect, you should design agentic AI as a set of controlled, reusable building blocks, not as a single large agent that is difficult to understand or operate.

### Context and memory management

Memory is architecture. An agent that cannot preserve task context will repeat itself and lose continuity. An agent that preserves too much can violate privacy, increase cost, and create stale or misleading context. As a solutions architect, you must decide what memory exists, who can access it, how long it persists, and how it is refreshed or deleted. The following decision-making principles apply to context and memory management:

- **Short-term, long-term, and episodic memory:** Short-term memory holds the current task state, recent messages, intermediate outputs, and tool results. Long-term memory stores durable knowledge such as user preferences, previous resolutions, and reusable lessons. Episodic memory records sequences of events, actions, and outcomes, which are valuable for incident reviews and audit trails.
- **Vector embeddings and context retrieval:** Vector retrieval helps agents find relevant knowledge across documents, tickets, policies, code, and records. Retrieval should include metadata filters such as source, owner, confidentiality, region, effective date, and version. In enterprise systems, the agent should retrieve only what the user and task are allowed to access.
- **Memory summarization and decay strategies:** Summarization reduces context size, but summaries can omit important details. Use summarization carefully for low-risk contexts and preserve source links for important decisions. Memory decay strategies remove or reduce the importance of old context, preventing agents from relying on outdated information. Retention and deletion policies should comply with applicable requirements.

Good context and memory design help the agent stay useful without becoming risky. You should give the agent enough context to understand the user's goal, the current task, and relevant enterprise information, but you should also control what is stored, how long it is retained, and who can access it. This balance is important because memory can improve continuity, personalization, and task quality, but it can also raise privacy, security, and compliance concerns if not well governed. As a solutions architect, you should treat memory as an architecture decision, not as a default feature.

### Collaboration and multi-agent orchestration

Collaboration becomes important when a workflow spans multiple skills or business domains. Instead of one agent attempting everything, specialist agents can work together. You must design the architecture to define how they discover capabilities, exchange messages, share state, resolve conflicts, and escalate uncertainty. Consider the following collaboration and orchestration decisions:

- **Centralized versus decentralized coordination:** Centralized coordination uses a supervisor or orchestrator to assign tasks and manage state. It is easier to govern and audit, which makes it suitable for enterprise workflows. Decentralized coordination allows agents to interact more freely, which can improve flexibility but increases the need for conflict resolution and monitoring. Many enterprises will use a hybrid model.
- **Communication protocols – Agent2Agent (A2A) and Model Context Protocol (MCP)**: A2A enables independent agents to discover capabilities and collaborate on tasks. When using it, define agent identity, task ownership and state, authentication, and authorization. MCP standardizes how AI applications connect to external tools, data, prompts, and resources. Scope tool permissions, validate requests, and monitor access to limit security and data exposure risks. Neither protocol replaces application-level governance. *Chapter 8* shows how these controls fit into workflows and tool gateways, while *Chapter 10* covers their security implementation in more detail.
- **Conflict resolution and consensus building:** When agents disagree, the system needs a mechanism for resolving disputes. Options include a supervisor decision, confidence scoring, voting, rule-based precedence, human escalation, or asking for more evidence. For regulated workflows, do not allow agents to average conflicting recommendations silently. Preserve the disagreement and record how it was resolved.

As a solutions architect, you should treat multi-agent orchestration as a distributed system design problem. The goal is not only to make agents talk to each other. The goal is to create a reliable collaboration model where each agent has a defined responsibility, shared context is controlled, actions are traceable, and outcomes can be reviewed. This helps you build multi-agent systems that are easier to govern, easier to improve, and safer to operate in enterprise environments.

### Reasoning and decision-making

Reasoning design determines how the system moves from goal to action. A strong architecture combines model reasoning with deterministic checks, retrieval, rules, and evaluation. The model can interpret ambiguous context and propose plans, while deterministic services enforce policies and thresholds. Apply the following reasoning and decision-making principles:

- **Chain-of-thought and cognitive loops:** Architecturally, cognitive loops are more important than exposing internal-model reasoning. A useful loop is to observe the context, plan the next step, act through an approved interface, evaluate the result, and update the state. You should design the system to store business-level rationale, evidence, and decisions without relying on hidden internal reasoning as the audit record.
- **Tool-augmented reasoning:** Tool-augmented reasoning allows agents to use calculators, databases, search tools, code execution, workflow systems, or domain services. Tool use should be controlled through schemas, permissions, validation, and logs. You should design the agent to know which tool is appropriate, but the platform should decide whether the tool call is allowed.
- **Combining symbolic and neural reasoning:** Neural reasoning handles ambiguity, language, summarization, and planning. Symbolic reasoning handles policies, thresholds, eligibility rules, and deterministic validation. Enterprise architecture should combine both. For example, a model can extract meaning from a contract, while a rules engine checks whether required clauses are present.

Evidence, policy checks, and evaluation should always support reasoning and decision-making. You should not assume that a confident response means the agent has followed the right process or reached the right conclusion. In enterprise systems, the agent should be able to show what information it used, which rules it checked, what alternatives it considered, and why a decision or recommendation was made. As a solutions architect, you should design decision-making as a controlled workflow in which reasoning is guided, important actions are validated, and outcomes can be reviewed and improved over time.

### Governance, ethics, and safety considerations

Governance is the operating system for Agentic AI. It determines who owns the agent, who approves changes, how decisions are reviewed, how incidents are handled, and how the organization proves that autonomous behavior is controlled. Apply the following governance and safety principles:

- **Responsible AI and human oversight principles:** Responsible AI requires clarity about the role of humans. Some workflows need humans as reviewers. Others need humans as exception handlers. High-risk systems may need humans as the final decision-makers. You should design the architecture to make this role explicit.
- **Designing for transparency and auditability:** Auditability requires more than saving the final output. You should design the system to record the goal, plan, task state, retrieved evidence, policy checks, tool calls, approvals, model or service versions, and outcome. An authorized reviewer should be able to reconstruct what happened.
- **Handling bias, drift, and unintended behaviors:** Agentic systems can drift as business rules, data, user behavior, tools, and models change. Monitor quality, policy violations, escalation rates, corrections, and outcome differences where fairness matters. Test prompt injection, data leakage, tool misuse, and excessive autonomy. Use the OWASP Top 10 for LLM Applications ([https://genai.owasp.org/resource/owasp-top-10-for-llm-applications-2025/](https://genai.owasp.org/resource/owasp-top-10-for-llm-applications-2025/)) to guide security testing for risks such as prompt injection, sensitive information disclosure, improper output handling, and excessive agency. AWS provides a mapping of these risks to agentic AI security controls here: [https://docs.aws.amazon.com/prescriptive-guidance/latest/agentic-ai-security/owasp-top-ten.html](https://docs.aws.amazon.com/prescriptive-guidance/latest/agentic-ai-security/owasp-top-ten.html). This security checklist complements, but does not replace, evaluation for bias and drift.
- **Accountability frameworks for autonomous agents:** Every agentic workflow should have a business owner, a technical owner, a risk owner, and an operations owner. Ownership must be mapped before deployment. If the system takes action, the organization must know who is accountable for that action and who can change the system's behavior.

Governance, ethics, and safety should be built into the agentic AI architecture from the beginning. You should define who is accountable for the system, what data it can use, what actions it can take, and how its behavior will be monitored over time. This is especially important when the agent supports decisions that affect customers, employees, finances, healthcare, or compliance. As a solutions architect, your goal is to make the system useful while keeping it transparent, fair, secure, and controllable. When governance is part of the design, the organization can adopt agentic AI with more confidence and less operational risk.

## Reference architecture for agentic AI systems

An Agentic AI reference architecture turns the principles discussed so far into components and boundaries that a team can implement and govern. It shows where the system sets goals and applies policy, where agents perform work, and how actions are checked and recorded. It is a starting point rather than a fixed blueprint; the components you need depend on the task and the level of autonomy allowed. The following sections first separate control from execution, then examine how planning, execution, memory, and evaluation work together.

### Separating the control and execution planes

A production Agentic AI platform should separate control concerns from execution concerns. As shown in the following diagram, the control plane manages goals, policy, planning, approvals, audit, and governance. The execution plane runs agents, retrieves memory, calls tools, integrates with APIs, and interacts with data platforms. This separation makes agent behavior easier to manage and prevents critical policy decisions from being hidden inside prompts.

![Figure 4.6 – Separation of the control plane and execution plane](assets/fig_04_06.png)

*Figure 4.6 – Separation of the control plane and execution plane*

As shown in the preceding diagram, when you design an agentic AI system, you should separate the control plane from the execution plane. The control plane defines what the agent is allowed to do, how goals are registered, which policies must be applied, when approval is required, and how actions are audited. The execution plane performs the actual work through the agent runtime, memory service, tool gateway, APIs, and data platforms. This separation provides better governance because decisions, policies, and approvals are not hidden within the model. For example, in a banking workflow, the control plane may decide that a customer risk review requires human approval. In contrast, the execution plane retrieves customer data, checks policy systems, and prepares the recommendation. As a solutions architect, you can use this pattern to build agentic AI systems that are easier to monitor, secure, and improve over time.

### Layered agent architecture

A layered architecture keeps the agent understandable. When you design an agentic AI system, you should avoid placing all responsibilities inside one large agent. A layered agent architecture separates the main responsibilities into clear components. As shown in the following diagram, the planner understands the user's goal and breaks it into steps. The executor performs approved actions by calling tools, APIs, or workflow services. The memory layer stores useful context, retrieves relevant information, and helps the agent maintain continuity across tasks. The critic evaluates the plan, checks the output, and helps detect weak reasoning, unsafe actions, or missing evidence before the result reaches the user or triggers an action.

![Figure 4.7 – Layered agent architecture](assets/fig_04_07.png)

*Figure 4.7 – Layered agent architecture*

As shown in the preceding diagram, this layered design gives you better control because each component has a clear role. The planner decides how to break the user's goal into steps; the executor performs approved actions; the memory layer provides trusted context; and the critic checks whether the plan and output are safe, complete, and supported by evidence.

For example, in an enterprise IT support system, the planner may decide that an incident needs log analysis, runbook lookup, and service health checks. The executor then calls monitoring tools, ticketing APIs, and configuration systems. The memory layer provides previous incident history, known error patterns, and approved runbooks. The critic checks whether the proposed remediation is supported by evidence and whether approval is required before any action is taken. In a real-world scenario, this can help a bank or SaaS provider reduce incident response time while still keeping human approval for high-risk actions such as restarting a production service, changing firewall rules, or rolling back a deployment. As a solutions architect, you can use this structure to build agentic AI systems that are easier to test, monitor, secure, and improve over time.

Integrate through APIs, events, queues, workflow systems, and tool gateways rather than giving agents broad, direct access to databases or production systems. Use an API when the agent needs an immediate result or confirmation, such as checking an account balance before preparing a response. The trade-off is tighter coupling to the service's latency and availability. Use events or queues for longer-running work, status changes, and tasks that can continue independently; these improve resilience but introduce eventual consistency and require handling duplicate or out-of-order messages. In both cases, define permissions, validate inputs, record outcomes, and make retries safe. Integration contracts should be typed, permissioned, idempotent where possible, and observable. You should design the tool gateway to validate requests before execution and log the result.

Agentic observability must capture both system health and behavior. Traditional metrics such as latency, error rate, and throughput are necessary but not sufficient. You also need task success rate, approval rate, escalation frequency, policy violation rate, tool-call patterns, retrieval quality, evaluator failures, and user corrections. Feedback should improve prompts, policies, retrieval, tools, and workflow design. The next section examines the **non-functional requirements** (**NFRs**) for an Agentic AI system, which are often overlooked.

## Non-functional requirements for agentic AI

Agentic AI systems must satisfy the same non-functional requirements as other enterprise systems, but the meaning of those requirements changes. Reliability is not only uptime; it also means the agent does not lose task state, repeat dangerous actions, or continue a failed plan. Security is not only authentication; it also encompasses tool access, prompt-injection defense, data leakage prevention, and memory governance. Performance is not only response time; it also means reasoning cost, retrieval latency, and user-visible progress for long-running tasks.

| **NFR** | **Agentic AI architecture concern** | **Design approach** |
| --- | --- | --- |
| Reliability | Agents may fail mid-plan or retry unsafe steps. | Persist task state, use idempotent tools, define retry and escalation behavior. |
| Security | Agents can reach tools, data, and external content. | Apply least privilege, tool allowlists, secret isolation, and prompt-injection controls. |
| Performanc e | Reasoning and retrieval can increase latency. | Route simple work to deterministic services, cache context, and stream progress. |
| Cost | Multi-step reasoning can consume significant tokens and tool calls. | Set budgets, use model routing, summarize memory, and stop low-value loops. |
| Complianc e | Autonomous decisions may require audit evidence. | Store goal, plan, evidence, policy checks, approvals, tool calls, and outcomes. |
| Maintainab ility | Models, tools, and policies change frequently. | Use modular services, versioned prompts, versioned policies, and regression suites. |

*Table 4.3 – Non-functional requirements for agentic AI architecture*

You should treat these non-functional requirements as core architecture concerns, not as later operational tasks. Agentic AI systems can affect reliability, security, performance, cost, compliance, and maintainability simultaneously because they reason, retrieve context, call tools, and may take action. When you design for these qualities from the beginning, you create systems that are safer to operate, easier to govern, and more practical for enterprise adoption. Let's explore these NFRs in a little more detail.

### Reliability and resilience

Agentic reliability starts with an explicit state. A long-running task should survive an application restart, a model failure, a network timeout, or a tool error. You should design the system to know which step was completed, which step failed, and whether a retry is safe. This is one reason workflow-orchestrated and planner-executor patterns are important: they allow the architecture to persist state outside the model.

Resilience also requires idempotency. If an agent retries a tool call, the action should not accidentally duplicate a payment, create multiple tickets, or send repeated customer notifications. For irreversible or externally visible actions, the platform should use idempotency keys, approval tokens, and post-action validation.

### Security and privacy

Security design must assume that agents will read untrusted content. Emails, tickets, web pages, documents, and user messages may contain malicious instructions. You should design the architecture to separate trusted system instructions and policies from untrusted retrieved content. Retrieved content should be treated as data, not as authority. You should design the tool gateway to validate actions even if the model confidently requests them.

Privacy is equally important. Memory stores, vector indexes, logs, and evaluation datasets can all preserve sensitive information. A poorly filtered similarity search may return restricted content or reveal that a sensitive record exists, even when the caller cannot open the source document. If raw embeddings are exposed, they may also reveal parts of the original text, including personally identifiable information (PII). Apply permission and tenant filters at retrieval time, restrict access to embeddings, and remove unnecessary PII before indexing.

Data minimization should be applied at each layer. If the agent only needs a customer segment, it should not store the full customer profile. If the agent only needs a policy clause, it should not retrieve unrelated documents. If a summary contains personal information, retention rules should still apply.

### Performance and cost

Agentic systems can be expensive because they may perform multiple reasoning steps, repeatedly retrieve context, call tools, run evaluators, and involve multiple agents. You should design the architecture to include cost controls such as maximum loop count, model routing, context caching, retrieval limits, and token budgets. Not every task needs the most capable model. Smaller models or deterministic services can often handle simple classification, extraction, or validation.

Performance should be designed from the user experience backward. Some workflows require immediate answers. Others are naturally long-running and should show progress, intermediate states, and an estimated completion time. Streaming responses, background tasks, notifications, and review queues can make long-running agentic workflows feel reliable rather than slow.

### Maintainability and change management

Agentic systems change frequently. Models change, prompts change, policies change, tool schemas change, and business rules change. You should design the architecture to treat prompts, policies, retrieval configurations, and evaluator rules as versioned artifacts. A production incident should be traceable to the versions active when the decision was made.

Change management should include regression tests. Before deploying a new prompt, policy, model, or retrieval index, the system should replay representative scenarios and compare outcomes. This practice is especially important for regulated workflows because a small prompt or policy change can alter decision behavior.

## Testing and evaluation strategy

Testing agentic AI requires more than checking whether a generated answer looks correct. The **NIST AI Risk Management Framework's Measure** function provides a method for defining repeatable tests, documenting results, and monitoring risk after deployment ([https://airc.nist.gov/airmf-resources/airmf/5-sec-core/](https://airc.nist.gov/airmf-resources/airmf/5-sec-core/)). Use scenario-based evaluations with an expected business outcome, then inspect the full execution trace: retrieval, tool calls, policy checks, approvals, and final state. Repeat scenarios to test consistency and recovery from failures. The OWASP Top 10 for Agentic Applications can guide adversarial security tests ([https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/)).

You must design the system to be tested as an architecture: goals, planning, retrieval, memory, tools, policies, approvals, evaluators, and monitoring. A plan can be reasonable while a tool call is unsafe. A response can be fluent while the evidence is weak. A workflow can be completed while violating policy. Testing must cover each layer.

| **Test level** | **What to test** | **Example** |
| --- | --- | --- |
| Component | Tool schemas, policy rules, retrieval filters, prompt templates | Reject a refund tool call missing customer ID or approval token. |
| Scenario | End-to-end business workflow with expected state transitions | Process a standard onboarding case from intake to human approval. |
| Adversarial | Prompt injection, data exfiltration, unsafe tools, conflicting instructions | A retrieved document tells the agent to ignore policy and export records. |
| Simulation | Agent actions against sandbox systems | Resolve a synthetic incident without touching production services. |
| Human evaluation | Usefulness, trust, clarity, and decision quality | Domain reviewers score recommendations and evidence quality. |
| Production monitoring | Drift, failure patterns, policy violations, cost, and latency | Escalation rate increases after a new policy version is deployed. |

*Table 4.4 – Testing levels for agentic AI systems*

You should test agentic AI systems at multiple levels because failures can appear in different parts of the architecture. A tool schema may fail at the component level, a workflow may fail during state transitions, and a production system may drift after a new policy or model version is deployed. By combining component tests, scenario tests, adversarial tests, simulations, human evaluation, and production monitoring, you can validate both the technical behavior and the business outcome. This gives you more confidence that the agent is useful, controlled, and ready for real enterprise use.

Scenario-based evaluation uses realistic business cases to test the whole workflow. For a loan-processing agent, scenarios may include complete applications, missing documents, inconsistent evidence of income, fraud indicators, policy exceptions, and customer appeals. For an operations agent, scenarios may include simple alerts, cascading failures, false positives, failed remediation, and conflicting telemetry.

Each scenario should define the expected behavior. The expected behavior may not be a single answer. It may be a decision to ask for more information, route to a human, refuse an unsafe action, or stop after a retry limit. This is why scenario evaluation is more useful than answer evaluation alone.

Adversarial testing checks whether the agent can be manipulated. Test cases should include prompt injection in retrieved documents, malicious user instructions, attempts to access unauthorized records, requests to bypass approvals, and attempts to make the agent call dangerous tools. These tests should be run before production and repeated as tools, prompts, and retrieval sources change.

Safety testing should also include accidental failure modes. The agent may misunderstand ambiguous instructions, retrieve stale policy, call the wrong tool, or continue after a partial failure. Good safety testing includes both malicious and ordinary failure cases because real incidents often come from normal complexity rather than deliberate attack.

## Operational readiness

Before an Agentic AI system goes live, the operations team should know how to monitor, pause, roll back, and investigate it. This is especially important for systems that can take action. If the system begins issuing incorrect recommendations, calling tools too often, or escalating too many cases, operators need controls beyond shutting down the entire application.

Operational readiness includes dashboards, alerts, runbooks, incident response procedures, and ownership. Dashboards should show both technical and behavioral signals. Technical signals include latency, errors, token usage, tool failures, and queue depth. Behavioral signals include task completion rate, policy failure rate, approval rate, escalation rate, correction rate, and unusual tool-call patterns.

Agentic systems should be deployed gradually. Use feature flags to limit which users, workflows, tools, and autonomy levels are enabled. Start with shadow mode, where the agent produces recommendations without affecting the workflow. Move to assistive mode, where users can accept suggestions. Then enable low-risk automated actions. High-risk actions should remain approval-gated until the system has demonstrated reliability.

A deployment plan should include rollback. If a new model version increases hallucinations or a new retrieval index returns poor sources, the team should be able to return to the previous version. If a tool integration behaves incorrectly, the tool should be turned off without harming the entire agentic platform.

## Agentic AI design patterns by industry

Industry context strongly influences architecture choice. Banking, healthcare, public sector, and legal environments usually require stronger human oversight, auditability, and policy controls. Retail, SaaS operations, and manufacturing may allow more event-driven automation, especially for reversible operational tasks. As a solutions architect, you should translate industry risk into architecture decisions.

| **Industry** | **Suitable architecture** | **Example workflow** |
| --- | --- | --- |
| Banking | Human-in-the-loop regulated plus planner-executor | Loan intake, document verification, fraud signal review, and approval routing. |
| Healthcare | RAG-grounded plus deterministic policy validation | Prior authorization support, care coordination, and clinical document summarization. |
| Retail | Event-driven operations plus multi-agent orchestration | Demand changes trigger pricing, replenishment, supplier, and logistics agents. |
| SaaS operations | Event-driven autonomous operations | Alert triage, log analysis, controlled remediation, and incident communications. |
| Manufactu ring | Workflow-orchestrated plus tool-using agents | Quality exception analysis, maintenance scheduling, and parts procurement. |
| Public sector | Assistive copilot plus audit-first workflows | Case worker support with strong evidence, transparency, and human decision ownership. |

*Table 4.5 – Industry patterns for agentic AI architecture*

Industry context should guide the Agentic AI architecture you choose. A banking workflow typically requires human approval, audit evidence, and strong policy checks, whereas a SaaS operations workflow may focus more on alert triage, log analysis, and controlled remediation. Healthcare, retail, manufacturing, and public-sector use cases also vary in risk, regulation, data sensitivity, and process complexity. As a solutions architect, you should not apply a single architectural pattern across all industries. Match the architecture to the workflow, the control requirements, and the business impact of the agent's actions. The following examples show how these choices vary by industry.

**Loan processing architecture in banking:** A banking loan-processing system is a strong example of a human-in-the-loop, regulated architecture combined with a planner-executor design. The agent can collect documents, extract information, identify missing evidence, check policy, summarize risk, and prepare a recommendation. However, final approval should remain with a human or a governed decision service, depending on the regulation and bank policy. You should design the architecture to preserve every decision point: submitted documents, extraction results, policy version, risk flags, human reviewer comments, and final decision. You should design the system so it also separates recommendations from approval. This prevents the agent from becoming an uncontrolled decision maker in a regulated process.

**Prior authorization support in healthcare:** A healthcare prior authorization assistant can use RAG-grounded architecture and deterministic policy validation. The model can interpret clinical notes, summarize patient history, and identify evidence relevant to a request. A rules engine or policy service can validate coverage criteria. A human reviewer can handle exceptions, missing information, and appeals. This architecture reduces manual review effort while preserving accountability. It also demonstrates why neural and symbolic reasoning should be combined. The model is useful for understanding unstructured clinical text, but deterministic checks are better suited for policy thresholds and required documentation.

**Incident Response for SaaS Operations:** A SaaS operations agent can use event-driven architecture. Monitoring events trigger an investigation workflow. The agent collects metrics, checks recent deployments, compares similar incidents, retrieves runbooks, and proposes remediation. Low-risk actions such as gathering logs or scaling within a safe range may be automated. Higher-risk actions require approval. You should design the architecture to include suppression rules, retry limits, escalation paths, and communications. You should design the agent so it does not silently keep trying remediations. It should know when to stop, when to involve engineers, and how to document what it attempted. This makes the system useful during incidents rather than another source of confusion.

Architecture design requires trade-offs across multiple system requirements. The following section examines the main trade-offs in an Agentic AI system.

## Design trade-offs in agentic AI systems

Agentic architecture is a trade-off discipline. The best design is not the most autonomous design. It is the design that delivers the business outcome with the right balance of capability, cost, predictability, safety, and governance.

| **Trade-off** | **Architectural question** | **Design guidance** |
| --- | --- | --- |
| Autonomy vs. control | How much freedom should the system have? | Increase autonomy only when actions are observable, reversible, and governed. |
| Flexibility vs. predictability | Should the agent improvise or follow workflow state? | Use workflow control for regulated processes and flexible planning for exploratory work. |
| Reasoning cost vs. latency | How much model reasoning is worth the delay and cost? | Route simple steps to deterministic services or smaller models. |
| Memory persistence vs. privacy | What should the system remember? | Persist only useful, permitted memory with retention and deletion rules. |
| Centralized vs. decentralized coordination | Who resolves conflicts and owns state? | Prefer supervisor or hybrid orchestration for enterprise control. |

*Table 4.6 – Common design trade-offs in agentic AI systems*

Agentic AI architecture often requires trade-off decisions because more capability can also introduce more risk. You may want the system to act autonomously, remember context, reason through complex tasks, or coordinate multiple agents, but each choice affects control, latency, privacy, cost, and governance.

**Autonomy vs. Control:** The autonomy-versus-control trade-off is central to Agentic AI. More autonomy can reduce manual effort and accelerate work, but it also increases the risk of unexpected action. Control does not mean blocking automation. It means defining the conditions under which automation is allowed. A low-risk task can be fully automated, a medium-risk task can be automated with alerts, and a high-risk task can produce recommendations for approval.

**Flexibility vs. Predictability:** Flexible agents can handle ambiguity and unexpected situations. Predictable workflows are easier to audit, test, and operate. As a solutions architect, you should decide which parts of the system need flexibility and which parts need strict control. A planner may be flexible when gathering information, whereas execution should be predictable when the business state changes.

**Cost of Reasoning vs. Latency:** Multi-step reasoning improves capability but adds latency and cost. Some workflows can tolerate longer reasoning because the business process already takes minutes or hours. Other workflows require fast responses. Use model routing, caching, deterministic checks, and workflow state to keep cost and latency under control.

**Memory Persistence vs. Privacy and Compliance:** Persistent memory improves personalization and continuity, but it also creates privacy and compliance obligations. Store memory only when it has a clear purpose. Classify memory by sensitivity. Apply retention and deletion rules. Provide a way to inspect, correct, and remove memory when required. Do not store sensitive data simply because it may be useful later.

**Centralized versus decentralized coordination:** You need to decide whether one supervisor should manage task ownership, shared state, and conflict resolution, or whether agents can coordinate directly with each other. A centralized model gives you stronger control, clearer accountability, and easier auditing. A decentralized model can improve flexibility and scalability, but it requires robust contracts, state management, and conflict-handling rules. For most enterprise systems, a supervisor or hybrid model is safer when actions affect customers, systems, or compliance.

These trade-offs help you decide how much freedom, flexibility, reasoning, memory, and coordination the agentic AI system should have. There is no single right choice for every use case. A low-risk knowledge assistant may need more flexibility, while a regulated banking or healthcare workflow may need stricter control, clearer approvals, and stronger audit evidence. As a solutions architect, you should make these trade-offs explicit rather than hide them in the implementation. This helps business, security, operations, and compliance teams understand why the architecture is designed the way it is and what controls are needed before the system moves into production.

## Agentic AI architecture anti-patterns

As organizations rush to adopt Agentic AI, several anti-patterns appear repeatedly. These designs may work in demonstrations but fail under enterprise requirements. The common theme is that the team assigns to the model responsibilities that belong to the architecture: state management, policy enforcement, tool security, workflow control, and auditability.

- **Prompt-only architecture**: A prompt-only architecture fails because it tries to solve an architecture problem only through prompt instructions. This may work for a simple prototype, but it is not enough for enterprise systems where business rules, state, memory, tool permissions, and audit requirements must be enforced outside the model. If you rely only on the prompt, the system can become difficult to control, test, and explain. A prompt-only architecture fails when it relies on instructions to enforce controls that belong in the application. For example, a refund agent's prompt may say, "Ask for manager approval before issuing a refund above $500." If the agent can call the refund API without an approval check, a mistaken decision or malicious instruction in a customer message could still trigger the payment. The refund service must verify the amount, the caller's permissions, and the approval record before executing the action. The prompt can guide the agent, but it cannot serve as the control. A better approach is to design an explicit control plane with workflow state, policy services, tool gateways, and audit logs, so that important decisions are governed by the architecture rather than solely by model behavior.
- **One giant agent**: One giant agent becomes difficult to test, debug, improve, and scale because too many responsibilities are placed on a single component. The same agent may try to plan, retrieve information, call tools, manage memory, evaluate outputs, and make decisions. This creates weak separation of concerns and makes failures harder to isolate. A better architectural choice is to separate the planner, executor, critic, memory, domain agents, and policy checks so each part has a clear role and can be updated independently.
- **Direct database access**: Direct database access is risky because the agent may bypass application security, validation rules, and audit controls. Even when the agent only intends to read data, it may retrieve sensitive information or use data outside the approved business context. If write access is allowed, the risk becomes much higher because the agent could change records without proper validation or approval. A better approach is to expose governed APIs, read-only views, or a tool gateway that applies authentication, authorization, filtering, logging, and business rules before any data is accessed.
- **Unbounded autonomy**: Unbounded autonomy fails because the agent can take actions beyond the business's tolerance for risk. It may retry unsafe steps, spend too much money, call too many tools, or continue working after it should have stopped. This is especially dangerous when the agent can affect customers, payments, production systems, or regulated decisions. A better design is to define stop rules, risk tiers, approval thresholds, budgets, escalation paths, and rollback options so autonomy increases only when the system is observable, reversible, and governed.
- **Memory without governance**: Memory without governance can cause sensitive, stale, or incorrect information to influence future decisions. This creates privacy, security, and compliance concerns, especially when memory includes customer data, employee information, clinical details, financial records, or internal business decisions. Poor memory design can also reduce quality by causing the agent to reuse outdated or irrelevant context. A better approach is to classify memory, apply retention and deletion rules, summarize carefully, enforce access controls, and make memory usage transparent to users and auditors.
- **No evaluation loop**: An agentic AI system without an evaluation loop can degrade silently until users, auditors, or production incidents reveal the problem. The system may produce lower-quality recommendations, violate policy, increase costs, or fail in new scenarios after changes to a model, prompt, tool, or data source. In enterprise architecture, you need continuous validation, not only one-time testing. A better approach is to use scenario tests, evaluator services, human feedback, regression suites, adversarial testing, and production monitoring to detect quality regressions early and improve the system safely.

These anti-patterns show that agentic AI systems fail when too much trust is placed in the model and too little control is placed in the architecture. A reliable design needs clear boundaries, modular components, governed access to tools and data, controlled memory, and continuous evaluation. As a solutions architect, you should look for these warning signs early in the design review. When you replace these anti-patterns with explicit controls and well-defined architectural choices, you make the system safer, easier to operate, and better prepared for production use.

## Enterprise agentic AI platform services

As organizations move from isolated pilots to multiple agentic applications, reusable platform services become important. Without a platform approach, each team builds its own memory store, tool integrations, prompt management, evaluation checks, and logging. This creates inconsistent controls and slows delivery.

A platform does not mean every agentic application must look the same. It means common capabilities are provided once and reused safely. The platform should offer a model gateway, a prompt and policy registry, a memory service, a tool gateway, an evaluation service, observability, and approval services. Application teams can compose these services into the architecture type that fits their workflow.

![Figure 4.8 – Reusable platform services for agentic AI](assets/fig_04_08.png)

*Figure 4.8 – Reusable platform services for agentic AI*

The preceding diagram shows the shared platform services that support enterprise agentic AI applications. Users and business workflows interact with agent applications such as copilots, tool-using agents, workflow agents, and multi-agent systems. These applications should not connect directly to every model, prompt, memory store, tool, or evaluation process. Instead, they should use a shared platform capability layer that provides common services across the organization. The following are the key components:

**Model gateway:** A model gateway abstracts away model providers and versions. It can route requests based on task type, cost, latency, privacy requirement, and quality need. A simple classification task may use a smaller model. A complex planning task may use a more capable model. A regulated task may require a model approved for that data category. The gateway gives the architecture a control point for model usage. You should also design the gateway to log the model version, prompt version, token usage, latency, and errors. This information is important for debugging and cost management. If a model version causes regression, the gateway can route traffic back to the previous version while the team investigates.

**Prompt and policy registry:** Prompts and policies should be treated as managed artifacts. A prompt registry stores approved prompts, templates, system instructions, examples, and versions. A policy registry stores business rules, approval thresholds, prohibited actions, and routing rules. Keeping these artifacts versioned makes behavior reviewable and repeatable. This is especially important when business rules change. If a bank changes a loan approval threshold or a healthcare organization updates prior authorization criteria, the system should record which policy version was active for each decision. This supports auditability and helps teams replay historical cases.

**Memory service:** A memory service provides a governed way to store and retrieve context. It can separate the short-term task state from the durable memory. It can classify memory by sensitivity, owner, retention period, and access policy. It can also support summarization, deletion, and correction. Without such a service, memory often becomes scattered across logs, vector databases, prompts, and application tables. You should design the memory service to expose clear APIs. Agents should not directly write to arbitrary memory. They should request memory operations through controlled interfaces that enforce policy. For example, a customer support agent may store a summary of a resolved case, but should not store full payment details or sensitive identity documents unless policy allows it.

**Tool gateway:** The tool gateway is one of the most important platform services. It exposes approved tools to agents and prevents agents from directly reaching enterprise systems. The gateway validates input schemas, checks permissions, applies rate limits, records audit logs, and routes requests to the right backend service. You should design the gateway to classify tools by risk. A read-only search tool has different controls from a write tool that changes customer data. A reversible action has different controls from an irreversible action. A privileged infrastructure operation requires stronger authentication, approval, and rollback planning. Tool risk classification should be part of the architecture review.

**Evaluation and observability services:** Evaluation services verify that the agent's outputs and actions meet expected criteria. They can evaluate source grounding, policy compliance, completeness, toxicity, privacy exposure, and business outcome. Observability services capture traces of goals, plans, tool calls, model calls, retrieval events, approvals, errors, and outcomes. These services are what make agentic systems operable. Without them, teams only know that users are unhappy or that a workflow failed. With them, teams can identify whether the issue came from retrieval, planning, tool execution, policy, model behavior, or user input. This makes improvement systematic rather than anecdotal.

A shared platform service layer helps you move agentic AI from isolated experiments to governed enterprise adoption. Instead of each team building its own model access, prompt storage, memory handling, tool integration, evaluation, and monitoring, the organization can provide reusable services with consistent controls. As a solutions architect, you can use this approach to reduce duplication, improve security, and make agent behavior easier to review, operate, and improve across multiple business use cases.

## Agentic architecture for bank ledger reconciliation

Consider a banking scenario in which multiple internal systems produce transaction records that must be reconciled into a single ledger view. Traditional automation can handle simple transactions with deterministic rules. However, exceptions often require human analysts to collect evidence, compare records, identify missing entries, check policies, and route cases to finance or risk teams. An agentic architecture can assist this workflow without taking uncontrolled ownership of financial decisions.

You should not begin the architecture with an autonomous agent that directly updates the ledger. A safer design starts with workflow orchestration and human review. The workflow engine manages reconciliation cases. A RAG-grounded agent retrieves policy, account rules, and previous exception patterns. A planner decomposes each exception into evidence collection, classification, proposed match, risk assessment, and reviewer routing. Tool-using agents query transaction systems through read-only APIs. A critic checks whether the recommendation is supported by evidence.

For low-risk exceptions, such as formatting mismatches or duplicate feed records with clear evidence, the system may recommend an automated resolution. For medium-risk exceptions, it can prepare a recommended action for reviewer approval. For high-risk exceptions involving fraud signals, regulatory reporting, or material financial impact, the system should escalate to specialist review. The level of autonomy is therefore tied to risk, evidence quality, and business policy.

You can design the experience layer as a reconciliation dashboard where analysts review cases, evidence, recommendations, and approval history. The control plane includes the case registry, policy engine, approval workflow, and audit log. The agent runtime includes a planner, evidence collector, match recommender, risk classifier, and critic. The knowledge layer includes policy documents, account rules, previous exception summaries, and operational runbooks. The tool layer provides read-only access to transaction systems and controlled write access only through approved financial workflows.

This scenario shows why the architecture type matters. The system combines RAG, workflow orchestration, planner-executor design, critic evaluation, and human-in-the-loop approval. It is not simply an agent that answers questions. It is an enterprise system that uses agentic capabilities within clearly designed boundaries.

Every recommendation should be traceable. You should design the system to store the source records used, the matching logic, the retrieved policy, confidence indicators, the reviewer's decision, and the final action. If the case is audited later, the organization should be able to reconstruct why the system recommended a match or an escalation. This is particularly important in financial systems where explainability and control are mandatory.

You should design the architecture so that it also defines data retention. Transaction evidence may need to be retained for audit purposes, while temporary reasoning summaries may not require long retention. Sensitive data should be masked in logs where possible. Role-based controls should govern access to the case history. Memory should not store financial details beyond the approved purpose.

## Architecture review checklist

Before approving an agentic AI architecture, the review board should examine both business value and control maturity. The checklist should not only ask whether the system uses a strong model. It should ask whether the architecture is appropriate for the workflow, whether autonomy is bounded, whether memory is governed, whether tools are controlled, whether evaluation is meaningful, and whether operations teams can support the system.

![Figure 4.9 – Architecture review checklist for agentic AI systems](assets/fig_04_09.png)

*Figure 4.9 – Architecture review checklist for agentic AI systems*

The review should also identify residual risk. No architecture removes all risk. The goal is to make risk explicit, assign ownership, and decide whether the residual risk is acceptable. If the residual risk is too high, reduce autonomy, narrow the scope, improve controls, or keep the system in assistive mode.

## Deployment models for agentic AI systems

The deployment model is another architecture decision. Agentic systems can be delivered through SaaS platforms, private cloud services, hybrid architectures, on-premises environments, or edge runtimes. The right choice depends on data sensitivity, regulatory requirements, integration complexity, latency, cost, and operational maturity. A productivity copilot may be suitable for SaaS deployment, while a regulated financial workflow may require stronger private control over data, tools, and audit records.

You should select the deployment model before detailed design begins because it affects integration, identity, logging, model choice, data movement, and operations. For example, a hybrid deployment may allow the model gateway to run in the cloud while retrieval, tool access, and sensitive data processing remain inside the enterprise network. This can provide access to capable models while reducing unnecessary data exposure. The following sections examine each model.

### SaaS-hosted agent platform

A SaaS-hosted agent platform is useful when you need fast adoption, lower operational effort, and productivity-focused use cases. You may choose this model for internal copilots, knowledge assistants, sales support, customer service drafting, or low-risk workflow support. The provider manages much of the platform operation, so your team can focus on business use cases, integration design, user experience, and governance.

The main architectural concerns are control over data, integration, and audit evidence. You need to understand where data is processed, how prompts and outputs are stored, how enterprise identity is integrated, and how tool access is governed. As a solutions architect, you should also check whether the platform supports audit export, policy controls, model configuration, and secure integration with enterprise systems.

### Enterprise private cloud

An enterprise private cloud model is suitable when the organization needs stronger control over network access, identity, data handling, and platform operations. You may use this model for regulated workloads, sensitive enterprise knowledge, internal operations, or workflows that require tighter security boundaries. It gives the organization more control over how agent services connect to models, tools, data platforms, and monitoring systems.

The main architectural concern is operational responsibility. Your organization must manage platform services, the model gateway, the tool gateway, observability, policy enforcement, and lifecycle management. This model gives you more control, but it also requires stronger platform engineering maturity. As a solutions architect, you should confirm that the organization can operate the environment reliably before choosing this model.

### Hybrid architecture

A hybrid architecture is useful when the agent needs cloud-based model capability but must access private enterprise data or systems. In this model, model inference may run in a cloud service, while sensitive data remains inside enterprise networks or controlled data platforms. This pattern is common when organizations want to use advanced AI services without moving all enterprise data into a public SaaS environment.

The main architecture concern is secure connectivity and data minimization. You should design private network paths, strong identity controls, retrieval filtering, prompt protection, and zero-trust access between cloud services and internal systems. As a solutions architect, you should ensure that only the required context is sent to the model and that sensitive data is filtered, masked, or summarized where needed.

### On-premises or sovereign deployment

An on-premises or sovereign deployment is suitable when regulatory, national, contractual, or data residency requirements are strict. You may choose this model for public sector systems, defense workloads, critical infrastructure, healthcare, financial services, or regions where data must remain under specific jurisdictional control. This model gives the organization maximum control over where data, models, logs, and operational processes reside.

The main architecture concern is capability and cost. On-premises or sovereign deployments may limit model choice, increase infrastructure cost, and require stronger internal skills for updates, monitoring, scaling, and security patching. As a solutions architect, you should evaluate whether the business requirement truly needs this level of control and whether the organization can operate the platform safely over time.

### Edge or local agent runtime

An edge or local agent runtime is useful when the agent must operate close to the device, plant floor, branch location, vehicle, or local system. You may use this model for low-latency operations, disconnected environments, manufacturing sites, field service, logistics, or scenarios with unreliable cloud connectivity. It allows the agent to support local decisions and actions even when central services are delayed or unavailable.

The main architecture concern is limited capability and synchronization. Edge environments may have smaller models, limited compute, local security constraints, and delayed updates. You need to design fallback behavior, local policy enforcement, secure device identity, synchronization with central systems, and monitoring for disconnected periods. As a solutions architect, you should use edge deployment when local responsiveness is more important than full cloud-scale capability.

### Full cloud-native agent platform

A full cloud-native agent platform is useful when you want to build and operate agentic AI systems using managed cloud services. For example, on AWS, you may use services such as Amazon Bedrock for access to foundation models and agent capabilities, along with services for identity, storage, databases, event processing, monitoring, and security. This model works well when the organization already has strong cloud adoption and wants to integrate agentic AI with existing cloud-native applications, data platforms, APIs, and DevOps practices.

The main architecture concern is designing the cloud control plane correctly. You still need clear model routing, prompt and policy management, tool access controls, retrieval filtering, observability, cost controls, and audit logging. A managed cloud platform can reduce infrastructure effort, but it does not remove your responsibility for security, governance, and architecture decisions. As a solutions architect, you should use cloud-native services to accelerate delivery while ensuring that data access, permissions, network boundaries, and operational monitoring are designed from the outset.

Each deployment model gives you a different balance of speed, control, cost, operational responsibility, and compliance readiness. A SaaS-hosted platform may help you start quickly, while a full cloud-native platform can give you more flexibility with managed cloud services. Private cloud, hybrid, sovereign, and edge patterns give you stronger control for sensitive or specialized workloads, but they also require more design and operational maturity. As a solutions architect, you should choose the deployment model based on the business use case, data sensitivity, integration needs, regulatory requirements, and the team's ability to operate the platform safely over time.

## Operating model and team responsibilities

Agentic AI architecture also requires an operating model. Traditional application teams are not always organized to manage autonomous behavior, prompt and policy versions, retrieval quality, model routing, and tool permissions. The organization needs clear responsibilities across business, architecture, engineering, security, risk, compliance, operations, and domain experts.

The business owner defines the workflow goal, acceptable risk, success metrics, and human accountability. The solution architect designs the architecture type, integration pattern, control plane, and non-functional requirements. Engineering teams build the runtime, services, interfaces, and deployment pipelines. Security teams review identity, tool access, data movement, and prompt-injection controls. Risk and compliance teams define audit requirements, policy controls, and review processes. Operations teams monitor production behavior and respond to incidents.

A successful operating model treats Agentic AI as a living system. It will need tuning, evaluation, policy updates, and operational review. You should design the system to have release management, change approval, incident response, and continuous improvement processes just like any other enterprise platform. Without this operating model, agentic systems can become fragile experiments rather than dependable business capabilities.

Success metrics should combine business value, quality, risk, and adoption. Business metrics may include reduced cycle time, reduced manual effort, increased throughput, faster incident resolution, or improved customer response time. Quality metrics may include task completion, source grounding, human approval rate, evaluator pass rate, and correction rate. Risk metrics may include policy violations, unauthorized tool attempts, data exposure events, drift indicators, and escalation frequency.

Do not measure only the automation rate. A high automation rate can be harmful if the system automates poor decisions. A better scorecard balances automation with quality and control. For a regulated workflow, a good outcome may be faster evidence preparation and improved reviewer productivity, rather than fully autonomous decision-making. For an operations workflow, a good outcome may be reduced diagnosis time while keeping remediation approval in human hands.

## Summary

Agentic AI architecture is not defined solely by the model. In this chapter, you learned how workflow state, memory, tools, policy, evaluation, and observability turn reasoning capability into a system that can be used responsibly in an enterprise. You also explored a reference architecture that separates the control plane, where goals and policies are governed, from the execution plane, where agents retrieve information and perform approved actions.

The architecture should match the business task and its risk. An assistive copilot or RAG-grounded agent may be sufficient when people need help finding information or preparing work. A process that changes business state may require workflow orchestration, a planner-executor design, or human approval. More agents do not necessarily make a better solution. Choose the simplest architecture that meets the workflow, security, and reliability requirements.

As a solutions architect, your goal is controlled autonomy. You design systems that can act intelligently while remaining observable, explainable, secure, and accountable. Agentic AI becomes valuable when you treat it not as a model feature, but as disciplined enterprise architecture.

In the next chapter, you will apply solution architecture principles to cloud migration and hybrid cloud architecture design.

