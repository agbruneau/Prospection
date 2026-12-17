# Chapter 2: Understanding Generative AI and Agentic AI Architectures

As you design modern enterprise applications, generative AI is no longer something you add as a simple model call. It becomes part of the application architecture. You need to decide how the system will receive prompts, retrieve enterprise context, protect sensitive data, control model access, validate responses, monitor usage, manage cost, and involve humans when the output affects business decisions.

Architects now need to design systems that generate content, retrieve trusted context, use tools, and operate safely under governance constraints. This chapter focuses on that architectural problem. You will examine generative AI and agentic AI from the perspective of a solutions architect, not from the perspective of model training or product hype.

In this chapter, you will build a foundation in **generative AI** (**GenAI**) and agentic AI. You will learn how agentic AI differs from a simple generative AI application or a basic AI agent. The goal is to help you decide when a simple prompt-response system is enough, when tool-based automation is useful, and when agentic behavior is justified because the workflow requires goals, planning, state, memory, access to tools, and human approval.

You should read this chapter as a bridge between AI concepts and solution architecture. The goal is not to train you to build foundation models from scratch, but to help you design enterprise systems that use these models safely, reliably, and cost-effectively. Later chapters will build on this foundation by going deeper into agentic AI architecture principles, design patterns, security, reliability, operations, and cost optimization.

In this chapter, you will build a foundation in generative AI and agentic AI architecture. You will learn about the following topics:

- What is generative AI?
- Evolution of AI systems
- Generative AI application architecture: Core building blocks
- Common generative AI model architectures
- Enterprise use case: Content and knowledge generation with RAG
- Generative AI risks and architectural mitigations
- What is agentic AI?
- Generative AI versus an AI agent versus agentic AI

Now, let us begin with the architecture foundations that help you design generative AI and agentic AI systems responsibly.

## What is generative AI?

**GenAI** is now embedded in many digital tools, but as a solutions architect, you need to look beyond the user experience. You need to understand how prompts, tokens, model inference, context, security, and response handling fit into an enterprise architecture.

However, while generative AI tools are widely used, an important question remains: have you ever stopped to think about what generative AI actually is and how it works at a fundamental level?

Generative AI refers to AI systems that create new content such as text, images, code, audio, video, or structured responses. Unlike traditional machine learning systems that usually classify, predict, or detect patterns for one specific task, generative AI can produce new outputs based on the prompt and context it receives.

You will often hear the terms **large language model** (**LLM**) and **foundation model** (**FM**). An LLM is typically a language-focused foundation model. A foundation model is a broad pre-trained model that can be adapted to different tasks. Some foundation models are text-only, while others are multimodal and can work with images, audio, video, or structured inputs depending on how they were trained and exposed by the provider. Let's look at the key differences between LLMs and FMs.

| **Dimension** | **Large language model (LLM)** | **Foundation model (FM)** |
| --- | --- | --- |
| Definition | A large model trained mainly for understanding and generating language. | A large base model trained on broad data that can be adapted for many downstream tasks. |
| Primary focus | Language tasks such as text generation, summarization, and question answering. | General-purpose capabilities across domains and tasks. |
| Data types | Primarily text and code. | Text and, in many cases, other modalities such as images, audio, and video. |
| Input and output | Mostly text input and text output. | Can support multiple input and output types depending on the model. |
| Typical enterprise use cases | Chatbots, document summarization, email drafting, code assistance. | All LLM use cases plus multimodal scenarios such as image analysis, speech processing, and video understanding. |
| Relationship | Often a language-focused type of foundation model. | An umbrella category that includes LLMs and other large pre-trained models. |
| Architectural implication | Simpler integration, usually via text-based APIs. | Requires broader architectural considerations for multimodal data and processing. |
| Solutions architect takeaway | Use LLMs when your solution mainly needs text-based intelligence such as chat, summarization, or code assistance with simpler integration and lower architectural complexity. | Use FMs when you need a platform that can support multiple data types, broader use cases, and evolution toward multimodal or agentic systems. |

*Table 2.1 – Comparison between LLMs and FMs*

For solution design, a key consideration is how generative AI interacts with users and systems. Instead of relying solely on predefined inputs, generative AI systems respond dynamically to prompts, context, and conversation history. This makes them highly adaptable and suitable for a wide range of enterprise use cases.

From an architectural perspective, you should think of generative AI as a platform capability rather than a single feature. A production solution usually includes model access, prompt orchestration, retrieval, security controls, evaluation, observability, and cost management.

In simple terms, generative AI allows systems to move from "analyzing information" to "creating information." This shift is the foundation of many modern digital experiences and a key reason generative AI has become a critical topic for solutions architects.

### Why generative AI matters to solutions architects

As a solutions architect, you need to translate business interest in generative AI into practical design choices. The value does not come only from using a powerful model. It comes from connecting the model to the right data, workflow, user experience, and governance controls.

For example, a bank that wants a policy assistant cannot rely only on a model prompt. It needs access to approved policy documents, identity-based filtering, audit logs, and human review for regulated answers. An e-commerce company that wants personalized product content must design for response speed, brand safety, catalog freshness, and cost per generation.

Each business driver should map to an architecture decision. If the driver is employee productivity, you may need RAG, enterprise search, document access, and permission filtering. If the driver is customer experience, you need to design for latency, fallback, response quality, and escalation. If the driver is automation, you need tool permissions, workflow state, and approval controls. If the driver is cost efficiency, you need token controls, caching, model routing, and usage monitoring.

Before you design a generative AI application, it helps to understand what happens between the user prompt and the final response. The application first prepares the prompt in a form the model can process, then provides the model with the available context, and finally applies controls before returning the answer to the user. This flow is important because each step creates an architecture decision that affects cost, latency, quality, safety, and governance.

![Figure 2.1 – Basic generative AI inference flow](assets/fig_02_01.png)

*Figure 2.1 – Basic generative AI inference flow*

As shown in the preceding diagram, the application sends the prompt to the model, where the input is tokenized and represented internally so the model can process the context and generate the next tokens in the response. The available context may include system instructions, conversation history, retrieved enterprise information, and formatting requirements. Before the response reaches the user, the application may apply guardrails, citations, validation rules, or tool routing. As a solutions architect, you should pay close attention to this flow because token count affects cost and latency, context affects answer quality, and controls help keep the application safe and reliable.

This is why generative AI matters to solutions architects. It shifts the design conversation from a single application feature to a full system encompassing data, security, integration, operations, and governance. Generative AI creates new opportunities, but the architecture determines whether those opportunities are safe, reliable, cost-aware, and useful in production.

## Evolution of AI systems

To fully understand why agentic AI is emerging now, it helps to look at how AI systems have evolved. As a solutions architect, this evolution will help you understand why earlier approaches worked for simple problems but fall short for modern, complex enterprise needs.

Early automated systems were largely rule-based. These systems followed predefined human-written rules and behaved predictably. While rule-based systems were easy to control, they were difficult to scale and adapt. Any behavior change required manual updates to rules, making them unsuitable for dynamic environments.

The next stage in the evolution of AI was reactive AI systems, including traditional chatbots. These systems could respond to user inputs, but only within a limited scope. Reactive chatbots relied on predefined intents, keywords, or decision trees. They were effective for answering simple, frequently asked questions, but they could not reason, plan, or handle unexpected scenarios.

With the introduction of generative AI, systems became more flexible. Generative AI-enabled assistants can understand natural language, generate human-like responses, and adapt replies based on context. However, these systems are still largely reactive. They respond when prompted but do not independently pursue goals or take actions beyond generating output.

Agentic AI represents the next step in this evolution. Instead of waiting for instructions, agentic systems can work toward defined objectives. They can analyze a goal, break it into smaller tasks, decide which actions to take, and adjust their approach based on feedback. This shift allows AI systems to participate more actively in workflows rather than acting as passive assistants.

From an enterprise perspective, this evolution enables new possibilities. For example, instead of a chatbot that answers questions about system health, an agentic system can monitor metrics, detect anomalies, investigate root causes, and trigger remediation steps. This reduces response time and improves operational efficiency.

It is important to recognize that this evolution does not eliminate earlier approaches. Rule-based deterministic systems, reactive chatbots, and generative AI assistants still have valid use cases. The key difference is knowing when autonomy is required. As a solutions architect, your role is to select the appropriate level of intelligence and autonomy based on business risk, complexity, and control requirements.

This progression matters because each step increases autonomy, integration complexity, and governance requirements. A rule-based system needs deterministic logic. A generative AI assistant needs trusted context and output controls. An agentic AI system needs workflow state, tool governance, approval boundaries, memory, observability, and stronger accountability.

## Generative AI application architecture: Core building blocks

As a solutions architect, you do not need to understand every mathematical detail of a foundation model, but you must understand the application architecture around it. A production generative AI system is not just a model call. It is a set of layers that manage user experience, context, security, model access, cost, evaluation, and operations.

When you design enterprise AI solutions, you must think beyond connecting to a model API. You are responsible for building a scalable, secure, and business-aligned system. The following diagram shows the core building blocks of a generative AI application. The details are explained in the sections that follow, so the diagram focuses on the layers and their responsibilities.

![Figure 2.2 – Building blocks of a generative AI system](assets/fig_02_02.png)

*Figure 2.2 – Building blocks of a generative AI system*

Let's look at each layer in detail.

- **Infrastructure and compute layer**: This layer provides the compute, storage, networking, and resilience needed to run AI workloads. Common components include managed model endpoints, GPU or accelerator capacity, serverless functions, containers, storage, network controls, and regional deployment choices. From an architectural decision perspective, you decide where inference runs, how the system scales, how latency is managed, how workloads fail over, and how cost is controlled. Key risks include capacity bottlenecks, high inference cost, poor regional design, and weak resilience planning.
- **Orchestration and governance layer**: This layer controls how prompts, workflows, policies, and safety checks are applied. Common components include a model gateway, prompt orchestration, a policy and guardrail service, a workflow engine, audit logging, and approval routing. From an architectural decision perspective, you decide which requests are allowed, which data can be used, when responses need review, and how decisions are logged. Key risks include prompt injection, unauthorized data access, missing audit evidence, and weak policy enforcement.
- **Context and data layer**: This layer gives the model a trusted enterprise context. Common components include document repositories, data pipelines, metadata, vector databases, search indexes, retrieval services, and permission filters. From an architectural decision perspective, you decide which sources are trusted, how data is chunked and indexed, how freshness is managed, and how access control is enforced during retrieval. Key risks include stale data, weak metadata, poor retrieval quality, and the exposure of information the user should not see.
- **Intelligence layer**: This layer includes the foundation model, inference configuration, prompt templates, evaluation logic, and response formatting. You usually consume models through managed services, but you still need to understand modality, latency, cost, context window, customization options, and governance requirements. From an architectural decision perspective, you decide which model family fits the use case, whether to use prompt engineering, RAG, fine-tuning, or model routing, and how to test output quality. Key risks include hallucination, high token cost, model drift, unsupported claims, and poor explainability.
- **Application layer**: This layer provides AI capabilities to users and systems. Common components include chat interfaces, portals, APIs, workflow queues, review screens, notifications, and feedback capture. From an architectural decision perspective, you decide how users submit prompts, how responses are reviewed, how errors are handled, and how feedback improves the system. Key risks include poor user experience, unclear trust boundaries, lack of fallback, and overreliance on generated output.

When you design with these layers in mind, you move the discussion from model selection to enterprise architecture. The bank policy assistant shows why model selection is only one architecture decision. The infrastructure must keep the service available, the data layer must retrieve current policies the employee is permitted to see, and the governance layer must record how an answer was produced and route sensitive questions for human review. The application must then present the answer and its source clearly. Giving each layer an owner and a way to detect failure makes the assistant easier to secure, monitor, and improve.

Next, let's look more closely at the major types of generative model architectures.

## Common generative AI model architectures

Different model architectures are designed for different problems. When you understand the trade-offs, you can guide stakeholders away from choosing a model only because it is popular. As a solutions architect, you normally consume these models through managed services rather than building them from scratch. However, you should still understand the main model families because they influence latency, cost, modality, explainability, customization, evaluation, and governance.

- **Generative Adversarial Networks** (**GANs**) use two neural networks: a generator and a discriminator. The generator creates synthetic examples, and the discriminator evaluates whether they look real. GANs can produce realistic images and synthetic data, but training can be unstable. A common training issue is mode collapse, where the generator produces limited variation rather than diverse outputs.
- **Variational Autoencoders** (**VAEs**) use an encoder-decoder architecture. The encoder maps input data into a compressed latent space, and the decoder reconstructs or generates data from that representation. VAEs are useful for anomaly detection, simulation, compression, and exploring patterns. The architectural concern is that the quality of the latent space affects how useful and realistic the generated output is.
- **Transformer-based models** use attention mechanisms to understand relationships between tokens in context. These models are the foundation for most modern LLMs used in summarization, question answering, code generation, and conversational systems. Architecturally, you should pay attention to context window size, inference latency, token cost, grounding, and output validation.

Other model families include diffusion models for high-quality image and video generation, sequence-to-sequence models for translation and summarization, and multimodal models that process multiple types of input. If your team fine-tunes or trains models, you also need to consider hyperparameters such as learning rate, batch size, number of epochs, generation temperature, and regularization techniques to reduce overfitting.

The following two tables compare common generative model approaches using practical enterprise examples. These categories can overlap: a sequence-to-sequence or multimodal model may also use a transformer architecture.

| **Model approach** | **Primary purpose** | **Enterprise example** |
| --- | --- | --- |
| Generative adversarial networks (GANs) | A generator creates samples while a discriminator tests how realistic they are. | A manufacturer creates synthetic images of rare defects to supplement an inspected image dataset. |
| Variational autoencoders (VAEs) | An encoder learns a probabilistic representation; a decoder reconstructs or generates samples. | A factory explores sensor patterns associated with unusual equipment behavior. |
| Transformer-based language models | Attention mechanisms use token context to generate text or code. | A bank policy assistant drafts answers using approved documents retrieved for the employee. |
| Diffusion models | Generate images or other media by learning to reverse a noise process. | A retailer drafts campaign images for a marketing team to review. |
| Sequence-to-sequence models | Transform an input sequence into an output sequence, often with an encoder-decoder design. | An insurer translates standard claims letters for review before sending them. |
| Multimodal models | Process or generate more than one data type, such as text and images. | An insurance assistant reviews a damage photo alongside a written claim for an adjuster. |

*Table 2.2a – Model approaches, purposes, and enterprise examples*

| **Model approach** | **Strengths and constraints** | **Selection guidance** |
| --- | --- | --- |
| Generative adversarial networks (GANs) | Can produce realistic samples, but training may be unstable or miss some variations. | Consider for synthetic visual data when you can validate coverage, quality, and privacy. |
| Variational autoencoders (VAEs) | Useful for learning data patterns, but generated images may be less sharp than alternatives. | Consider when understanding the data distribution matters more than visual detail. |
| Transformer-based language models | Flexible language capability, but answers can be wrong and inference cost can grow. | Use for language-heavy work; test grounding, access control, latency, and cost. |
| Diffusion models | Strong visual quality, with potential latency, intellectual property, and safety concerns. | Use when visual quality is important and a review process controls the output. |
| Sequence-to-sequence models | Effective for defined transformations, but meaning and terminology still need testing. | Use for repeatable translation or summarization with clear quality measures. |
| Multimodal models | Combines information across formats, but adds data, permission, and evaluation complexity. | Use when the task needs multiple input or output types and each is governed. |

*Table 2.2b – Model strengths and selection guidance*

The model choice should be driven by the workload, not by hype. For text-heavy enterprise workflows, transformer-based models are usually the most common choice. For image generation, diffusion models may be more appropriate. For synthetic visual data, GANs may still be useful. For analytical representation or anomaly detection, VAEs can be useful. Your decision should include modality, latency, cost, customization, explainability, and operational maturity.

## Enterprise use case: Content and knowledge generation with RAG

One of the most common and practical entry points for enterprises adopting generative AI is custom content and knowledge generation. As a solutions architect, you will often see this use case introduced early because it delivers visible business value with relatively low complexity.

In many organizations, a significant amount of time is spent creating, searching, and summarizing information. This includes writing marketing content, preparing internal documents, responding to customer queries, creating training material, and searching across large volumes of enterprise knowledge. Generative AI can assist with these tasks by producing human-like responses based on existing information.

A common example is an internal knowledge assistant. Employees often struggle to find the right information spread across wikis, documents, emails, and ticketing systems. Instead of manually searching multiple systems, a generative AI-powered assistant can answer questions in natural language by retrieving and summarizing relevant information. This improves productivity and reduces dependence on subject matter experts for routine questions.

Another widely adopted use case is content creation for marketing and communication teams. Generative AI can help draft blog posts, product descriptions, emails, and social media content. While human review is still required, generative AI significantly reduces the time needed to produce first drafts. This allows teams to focus more on creativity, brand alignment, and strategic messaging.

Customer support is another area where this use case is commonly applied. Instead of relying on static FAQs or scripted chatbots, organizations can use generative AI to produce more natural, context-aware responses. These systems can assist customers with common questions, guide them through processes, and escalate complex issues to human agents when required. From an architectural perspective, this reduces operational load while maintaining a consistent customer experience.

> **Note:** It is important to understand that generative AI in these scenarios does not replace human decision-making. Instead, it acts as an assistant that augments human capabilities. As a solutions architect, your responsibility is to design solutions that clearly define where generative AI is used, where human validation is required, and how outputs are monitored for quality and compliance.

When you design a generative AI application for enterprise use, the model should not directly access every data source or business system. You need an application flow that controls user access, sends the request to an agent, invokes the FM, retrieves the foundation model, retrieves trusted enterprise knowledge, and records activity for governance and audit. The following diagram shows a simplified architecture using AWS services as an example.

![Figure 2.3 – Enterprise knowledge assistant with RAG](assets/fig_02_03.png)

*Figure 2.3 – Enterprise knowledge assistant with RAG*

As shown in the preceding diagram, the user request enters through a controlled channel such as a chat UI, workflow UI, or API client. The API and access layer authenticate the request and route it to the agent runtime. The agent invokes a foundation model through Amazon Bedrock and retrieves trusted context from the enterprise knowledge layer, which may include documents in Amazon S3, a vector index, and structured operational data. Security and governance controls, such as IAM policies, guardrails, audit logs, and monitoring, apply throughout the flow to keep the system secure, traceable, and easier to operate in production.

From an architectural perspective, this pattern aligns with the fundamental principles of scalability, loose coupling, security, and automation. The generative AI layer is loosely coupled with backend systems through APIs, allowing you to scale components independently and evolve the system without breaking existing workflows. This design ensures that as user demand grows, you can scale horizontally, optimize performance, and maintain reliability.

The diagram also highlights the importance of security and governance. As you will see in *Chapter 10*, security must be applied at every layer of the architecture. In an enterprise knowledge generation use case, this means enforcing authentication, authorization, data masking, audit logging, and compliance checks before any response is delivered to the user.

Generative AI should never directly expose raw enterprise data without proper controls. As a solutions architect, you must clearly define trust boundaries and data access policies.

Operationally, this architecture must be monitored and continuously improved. Monitor latency, response quality, token usage, cost, retrieval quality, and failure handling. Measure response quality using a reviewed set of representative tasks, scoring answers for factual accuracy, relevance, completeness, grounding in approved sources, and policy compliance. In production, sample responses for human review and track corrections, escalations, and whether users successfully complete their tasks. Compare these measures after each change to the model, prompt, or retrieval pipeline. Automation and observability ensure that the AI assistant remains reliable under enterprise workloads and does not degrade user experience.

In *Chapter 8*, you will see how these foundational architectures evolve into more complex patterns. You will learn how to design systems that are not only capable of generating content but also capable of reasoning, planning, integrating with multiple services, and operating autonomously under defined constraints. The journey begins with custom content and knowledge generation, then progresses to building intelligent, reliable, enterprise-grade AI systems that fully align with business objectives.

## Generative AI risks and architectural mitigations

While generative AI offers significant benefits, it also introduces risks that you must understand as a solutions architect. Some risks arise from enterprise implementation, such as data privacy risks, cost growth, weak access controls, and overreliance. Other risks arise when your organization trains or fine-tunes models, including training instability, mode collapse, overfitting, poor latent representations, and evaluation gaps.

The diagram highlights the major enterprise risks. The table that follows connects these risks to practical architecture mitigations and human oversight requirements.

![Figure 2.4 – Key risks in generative AI architecture](assets/fig_02_04.png)

*Figure 2.4 – Key risks in generative AI architecture*

As shown in the preceding diagram, generative AI risks are not limited to response accuracy. You also need to manage data privacy, cost, misuse, reliability, and the possibility that users may depend too heavily on model output. As a solutions architect, you should address these risks through trusted sources, permission controls, token management, responsible AI controls, fallback paths, and human review for high-risk decisions.

The following table provides a more comprehensive view of these risks and the corresponding mitigation approaches:

| **Risk** | **Example** | **Architectural mitigation** | **Human oversight** |
| --- | --- | --- | --- |
| **Hallucination** | The model gives a confident but unsupported answer. | Use RAG, citations, answer validation, and fallback when evidence is missing. | Human review for regulated, financial, or customer-impacting responses. |
| **Data privacy** | Sensitive customer, employee, or regulated data is exposed. | Apply identity filtering, data masking, encryption, isolation, and audit logs. | Privacy or compliance review for high-risk data use. |
| **Cost growth** | Long prompts, repeated calls, or large context windows increase cost. | Use token budgets, caching, model routing, summarization, and usage dashboards. | Business approval for large-scale rollout or high-cost automation. |
| **Reliability variability** | Similar prompts produce different outputs or inconsistent wording. | Use templates, deterministic checks, schema validation, and regression tests. | Human review where wording changes legal, compliance, or customer meaning. |
| **Misuse and bias** | The system produces harmful, biased, or policy-violating content. | Use content filters, policy checks, safety classifiers, and escalation. | Human review for sensitive decisions and external communications. |
| **Training instability** | Custom model training behaves unpredictably or fails to converge. | Track training metrics, tune hyperparameters, use validation sets, and rollback versions. | Model owner approval before promotion to production. |
| **Mode collapse** | A GAN or generative model produces limited output variety. | Evaluate diversity, adjust training strategy, and test against representative samples. | Expert review for synthetic data used in business or model training. |
| **Poor latent representation** | A VAE or embedding space does not capture useful patterns. | Evaluate latent space quality, reconstruction error, clustering, and downstream task value. | Data science review before relying on generated insights. |

*Table 2.3 – Enterprise risks and mitigations for using GenAI*

Understanding these risks allows you to design AI systems that are not only powerful but also controlled, secure, and aligned with enterprise standards. As you continue into more advanced architectures, especially systems that introduce higher levels of automation, these risks become even more important to manage. In the next sections, you will see how these risks influence the transition from simple generative AI systems to more controlled, goal-driven agentic AI architectures.

## What is agentic AI?

As you work with modern AI systems, you will notice a shift from AI that only generates responses to AI that can help complete goals. Agentic AI matters because it shifts the architecture from a prompt-response system to one with goals, tools, memory, workflow state, policies, approval, and observability.

Agentic AI refers to bounded, goal-oriented AI systems that can plan and take actions within defined constraints. The word "bounded" is important. In enterprise systems, autonomy should always be limited by identity, policy, tool permissions, risk tiers, approval workflows, and monitoring.

Agentic AI does not mean that the model retrains itself during every workflow. In most enterprise systems, the agent updates context, task state, memory, or a plan. The underlying model weights usually remain unchanged unless a separate training or fine-tuning process is approved.

For example, a retail company may use an agent to improve customer support operations. The agent can monitor tickets, classify issues, retrieve customer history, recommend actions, and route exceptions. It may act automatically only for low-risk tasks, while supervisor approval remains required for refunds, fraud cases, or policy exceptions.

In another real-world use case, an enterprise can use agentic AI to support employee onboarding. The agent can collect missing details, prepare access requests, trigger equipment workflows, and track completion. The architecture still needs approval, audit logs, and rollback paths because the agent interacts with identity and enterprise systems.

Agentic AI systems normally work in a loop. They observe the current state, plan a step, act through an approved tool or workflow, evaluate the result, and continue until the goal is complete or the system reaches a stop condition.

It is also important to understand that agentic AI does not mean removing humans completely. In most enterprise settings, you design the system with clear boundaries, approval steps, and oversight to ensure AI acts safely and in accordance with business, security, and compliance requirements. Humans remain part of the loop in critical decisions.

Here is a simple architecture view to help you visualize agentic AI:

![Figure 2.5 – Agentic AI loop](assets/fig_02_05.png)

*Figure 2.5 – Agentic AI loop*

This diagram illustrates the **agentic AI loop**, a continuous cycle that allows an artificial intelligence system to function as an autonomous agent rather than just a passive tool. Unlike standard AI that responds to a prompt, an agentic system follows this self-correcting path to achieve a specific outcome:

- **Set goal**: The process begins with a high-level objective. Instead of needing step-by-step instructions, the agent is given an outcome (for example, "Research and book the best flight for my budget").
- **Plan**: The AI breaks the goal down into smaller, logical subtasks. It determines which tools it needs to use and in what order to reach the objective.
- **Act**: The agent executes the plan. This might involve browsing the web, using an API, writing code, or interacting with other software.
- **Observe**: After acting, the agent looks at the results. It checks for errors, gathers new data from the environment, and assesses whether the action moved it closer to the goal.
- **Learn or refine**: Based on the observation, the agent updates its plan, context, memory, or task state. In most enterprise systems, this does not mean retraining the underlying FM.

Understanding what agentic AI is and what it is not helps you avoid treating agents as simple chatbots or as fully independent workers. You should approach agentic AI as an architecture style for goal-oriented workflows that require strong control around actions, state, and accountability.

You have now explored generative AI, AI agents, and agentic AI. Although the terms sound similar, they serve different purposes in solution design. The next section compares them so that you can choose an approach based on the customer's requirements, desired level of automation, and control needs.

### Where agentic AI fits

You should not use agentic AI everywhere. It fits best when the work involves changing context, multiple steps, incomplete information, tool use, and judgment. If deterministic rules already solve the problem safely and efficiently, use the simpler design.

The following diagram helps you make that decision step by step. Use it with the checklist that follows, because the right answer depends on risk, controls, data quality, and operational maturity.

![Figure 2.6 – Agentic AI decision flow](assets/fig_02_06.png)

*Figure 2.6 – Agentic AI decision flow*

As shown in the preceding decision flow, use a traditional system when the rules are predictable. If the rules are not predictable but the task does not require tool actions, a generative AI application may be sufficient for content or reasoning. When approved tool actions are required for a narrow, well-defined goal, an AI agent may be appropriate. Use agentic AI when the goal is adaptive and multi-step, requiring planning, state, tool use, and governance controls. This flow is a starting point; validate the choice against risk, data quality, and operational maturity.

Before you choose an AI approach, you should confirm whether the use case really needs generative AI, an AI agent, or full agentic AI. Many business problems are better solved with deterministic automation, workflow rules, search, analytics, or standard application logic. The following checklist helps you review the use case and select the simplest architecture that safely meets the business need.

| **Recommended approach** | **When it fits** | **Example** |
| --- | --- | --- |
| **Use deterministic automation** | The rules are stable, inputs are structured, and the result must be repeatable. | Tax calculation, eligibility validation, fixed approval routing |
| **Use generative AI** | The user needs content generation, summarization, drafting, or knowledge assistance. | Policy summary, product description, internal knowledge assistant |
| **Use an AI agent** | The task has known steps and requires controlled access to one or more tools. | Check order status, create a ticket, update a case |
| **Use agentic AI** | The workflow is multi-step, context changes, and the system must plan or adapt under governance. | Incident triage, migration assessment, complex customer exception handling |
| **Do not use agentic AI yet** | The organization lacks monitoring, tool governance, data quality, or approval workflows. | Production system changes, regulated data access, or financial action without controls |

*Table 2.4 – Checklist for selecting the right AI approach*

As shown in the preceding checklist, the best architecture is not always the most advanced one. You should start with deterministic automation when the process is predictable and repeatable. Use generative AI when the main need is content or knowledge assistance. Use an AI agent when the system requires controlled access to tools. Use agentic AI only when the workflow requires planning, state, context, tool use, and governance. This approach helps you avoid unnecessary complexity while keeping business risk under control.

## Generative AI versus an AI agent versus agentic AI

As a solutions architect, you often help customers decide which technology approach fits a specific business problem. With the rapid growth of generative AI and agentic AI, it is easy for people to mix these terms. However, each approach is designed for a different purpose and offers varying levels of automation and control. When you clearly understand these differences, you make better design decisions and avoid unnecessary complexity.

Generative AI focuses on creating content. You give it a prompt, and it produces text, images, code, or other creative outputs. It is reactive. It only works when you ask it to do something. As you learned earlier in this chapter, this includes tasks such as summarization, question answering, idea generation, translation, and conversation support.

A real example is content automation for marketing teams. Teams can use generative AI to generate social media posts, product descriptions, and first drafts of technical content. Software teams may use coding assistants to accelerate routine development tasks. In both cases, the model can generate useful output, but humans or application logic still decide how that output is used.

Architecturally, a basic generative AI interaction is the simplest of the three approaches to integrate. The application calls a foundation model API, sends a prompt, and receives a response. The application controls how the output is used, with human review where quality or risk requires it.

An AI agent is the next step beyond generative AI. It does not just answer questions. It can perform actions using tools that you connect to it. These tools might be APIs, databases, internal systems, or external services. The agent can take a prompt, decide which tool to use, and return a result.

You can think of an AI agent as generative AI with the ability to take action. For example, a customer support agent can look up order details, cancel an item, and send an update to a user. The agent uses your defined steps and applies basic logic to them.

A real-world example is an e-commerce support agent. A customer asks about a delayed shipment. The agent retrieves order data, checks carrier status, and sends an update. The workflow is useful, but the agent should call only approved tools and should not perform high-risk actions without policy checks or approval.

Architecturally, AI agents introduce new components. You need tools, connectors, orchestration, and often short-term memory. You still keep humans in control because the agent only acts when you instruct it.

**Agentic AI** goes one level further. Instead of completing one task, it works toward a goal across many steps. You provide an outcome, and the agent plans, executes, evaluates, and adjusts its actions until it completes the goal. It can decide which tools to use, in what order, and how to correct mistakes.

You can think of agentic AI as a digital worker that can plan its own path. It still needs boundaries, permissions, and governance, but it can take initiative within those limits.

Take an example of reducing the cost of unattached cloud storage volumes. An operations team may ask an agent to find volumes that have been unattached for more than 30 days. The agent inventories the volumes, checks ownership and retention requirements, estimates the potential savings, and prepares a list for review. It can open cleanup tickets, but it should delete a volume only after the owner approves and a recoverable backup is confirmed. The agent then records the action and verifies that the volume was removed. This gives the agent a bounded goal while keeping data-loss decisions under human control.

Architecturally, agentic AI adds complexity. You need memory, planning modules, workflows, feedback loops, audit logs, tool orchestration, and safety controls. You must design it like you would other autonomous systems, with strict boundaries and monitoring to prevent unexpected actions.

The following table gives you a clearer view to help customers select the right approach:

| **Attribute** | **Generative AI** | **AI agent** | **Agentic AI** |
| --- | --- | --- | --- |
| **Main purpose** | Create content or responses from a prompt | Complete a defined task by using approved tools | Work toward a goal across multiple steps under governance |
| **Autonomy level** | Low. The model responds, but the application controls use of the output. | Medium. The agent can call tools for known tasks. | Bounded autonomy. The system can plan and adapt within defined limits. |
| **Trigger** | User prompt | User task request | Business goal |
| **Planning ability** | Can generate a plan in text, but does not execute it independently. | Can follow a simple task path and use selected tools. | Can plan, execute, observe, and adapt steps using tools and workflow state. |
| **Memory** | Prompt and conversation context only | Short-term task context | Workflow state, memory, and evidence with retention rules |
| **Tool usage** | Not required | Yes | Yes, selected independently |
| **Architecture complexity** | Low to medium | Medium | Higher because of planning, state, tools, safety, and audit needs |
| **Risks** | Quality, hallucination, and privacy risks | Tool misuse, data access, and action validation risks | Autonomy, tool execution, memory, cost, and governance risks |
| **Common use cases** | Summaries, content, chat | Customer support, order lookup, scheduling | Cost optimization, workflow automation, supply chain analysis |

*Table 2.8 – Comparison of generative AI, AI agents, and agentic AI*

You guide your customers to avoid overengineering a simple problem and underdesigning a complex one. When a customer needs content generation or a chatbot, you recommend generative AI. When a customer needs a task automated and already knows the steps, you recommend an AI agent. When a customer needs an outcome and the steps may change, you consider agentic AI with strong safeguards.

You also think about operational maturity. If the customer has limited monitoring or governance, you start with generative AI or a simple AI agent. If the customer already uses automation tools, approval workflows, and strong observability, you can consider agentic AI in a controlled way.

When you understand these differences, you help customers take the safest and most efficient path. You also protect them from unnecessary cost or complexity while still enabling innovation across their business.

## Summary

As you learned in this chapter, generative AI and agentic AI are not only model capabilities. They are enterprise architecture concerns. You also learned the major generative model families, including transformers, GANs, VAEs, diffusion models, sequence-to-sequence models, and multimodal models. As a solutions architect, you usually consume these via managed services, but you still need to understand their trade-offs in terms of modality, latency, cost, explainability, customization, and governance. You also examined the building blocks of a production application, an enterprise RAG use case, and the risks and controls that shape these systems.

The chapter introduced agentic AI as bounded, goal-oriented AI capable of planning, acting, observing, and refining its plan or state within defined constraints. You learned how it differs from generative AI and simpler AI agents, and why autonomy must be matched with tool governance, approval workflows, audit evidence, and operational controls.

Finally, you learned that agentic AI should not be used everywhere. It fits best in ambiguous, multi-step workflows where judgment is required. It often does not add value in stable or predictable systems. Your job is to guide customers toward the simplest solution that meets their needs while avoiding unnecessary complexity or long-term tech debt.

In the next chapter, you will examine the attributes and principles of solution architecture design, including scalability, resilience, performance, maintainability, and security.

