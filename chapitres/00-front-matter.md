![Solutions Architect's Handbook, Fourth Edition — Cover](assets/cover.jpg)

# Solutions Architect's Handbook

*Fourth Edition*

**Design agentic AI, cloud-native, and resilient enterprise architectures from strategy to production**

By Saurabh Shrivastava, Neelanjali Srivastav

![Packt Publishing logo](assets/packt_logo.png)

## Solution Architect's Handbook

*Fourth Edition*

Copyright © 2026 Packt Publishing

*All rights reserved*. No part of this book may be reproduced, stored in a retrieval system, or transmitted in any form or by any means, without the prior written permission of the publisher, except in the case of brief quotations embedded in critical articles or reviews.

Every effort has been made in the preparation of this book to ensure the accuracy of the information presented. However, the information contained in this book is sold without warranty, either express or implied. Neither the authors nor Packt Publishing or its dealers and distributors will be held liable for any damages caused or alleged to have been caused directly or indirectly by this book.

Packt Publishing has endeavored to provide trademark information about all of the companies and products mentioned in this book by the appropriate use of capitals. However, Packt Publishing cannot guarantee the accuracy of this information.

- **Portfolio Director**: Kartikey Pandey
- **Relationship Lead**: Aaron Tanna
- **Project Manager**: Sonam Pandey
- **Content Engineer**: Sayali Pingale
- **Technical Editor**: Aysha Nadeem
- **Indexer**: Hemangini Bari
- **Production Designer**: Ajay Patule
- **Growth Lead**: Deepak Kumar

First published: March 2020  
Second edition: January 2022  
Third edition: March 2024  
Fourth edition: November 2026

Production reference: 1201126

Published by Packt Publishing Ltd.  
Grosvenor House  
11 St Paul's Square  
Birmingham  
B3 1RB, UK.

ISBN 978-1-80611-413-9  
[www.packtpub.com](https://www.packtpub.com)

*To our beloved children, Sanvi and Shubh, whose boundless joy and happiness illuminate our lives.*

*– Saurabh and Neelanjali*

# Forewords

The solutions architect role requires both breadth and depth in technology and the ability to tie architectural choices back to business outcomes and return on investment. Drawing on more than 25 years in the IT industry building complex, highly scalable applications, I strongly believe those choices help customers get the most from their cloud strategy as they adopt generative and agentic AI. *Solutions Architect's Handbook* helps fill that skill gap by clarifying the role and grounding it in design principles. It uses reference architectures to illustrate patterns for cloud migration and cloud-native applications, showing how architects can design for security, reliability, performance, cost, and operational excellence.

I particularly appreciate the fourth edition of this book for its in-depth exploration of cloud-native architectural patterns and its extensive coverage of **generative AI** (**GenAI**) and agentic AI. The discussion on GenAI architecture and foundation models is thorough, offering insights into how agents use enterprise data and tools, and how architects can evaluate and govern their behavior. The book also covers various storage technologies, which are crucial for building a robust infrastructure for advanced analytics and machine learning. It also covers CloudOps, observability, and cost management, offering a comprehensive guide to moving GenAI and agentic AI applications from prototype to production. This is where forward-deployed engineers can add real value. By embedding with customer teams in their day-to-day workflows, they can see where the application fits, where users still need a workaround, and whether the results justify the investment. They bring those lessons back to the product team. When the same need shows up across customers, the product team can build a capability that serves many of them and makes the application easier to deploy at scale. This edition broadens your knowledge base and equips you with the practical know-how to implement these advanced technologies effectively.

I often see people looking to upgrade their skills or change their career paths to become solutions architects or forward-deployed engineers. Saurabh has put his years of experience into this book, making it very easy for anyone looking to upskill in their current role or explore future technologies. In the cloud and agentic AI era, this book covers all the key areas for aspiring and practicing solutions architects and forward-deployed engineers looking to keep their skills sharp.

*Rajesh Sheth*

*VP, Software Engineering, Amazon Bedrock, AWS*

The book's comprehensive coverage, from cloud migration and modernization to the cutting edge of generative and agentic AI, makes it an indispensable resource. It shows how agentic AI can support legacy modernization, including mainframe projects, by uncovering business rules, mapping dependencies, and supporting testing, offering a deep dive into the trends shaping the future of architectural design. This edition also reflects the growing role of forward-deployed engineers in modernization. Working alongside customer teams in their own environments, they help surface dependencies early and turn architectural decisions into changes that teams can roll out in stages and operate with confidence.

*Solutions Architect's Handbook* stands out for its holistic approach, covering a gamut of crucial aspects from functional architectures and integration to extensibility, reusability, usability, accessibility, cost management, and security. Its breadth of topics and practical insights make it a must-read and an invaluable reference for both aspiring and seasoned architects navigating the complexities of today's cloud-centric environment. Authored by Saurabh and Neelanjali, drawing from their rich experience, this handbook is a beacon for those striving to excel in the evolving landscape of solutions architecture.

*Rohan Karmarkar*

*Managing Director, Partner Solutions Architecture, AWS*

Often, IT professionals want to switch roles but lack direction on how to be successful on that path. This book focuses on how to make an effective transition from an existing IT role to a solutions architect role. It explains the steps to start that journey in a logical way. It starts with a simple, relatable explanation of what this role entails and how it differs from a few similar profiles. Then it covers the technical skills and knowledge needed to succeed as a solutions architect. It begins with basic design pillars and architectural principles (such as high availability, reliability, performance, security, and cost optimization), then dives deep into each one. The book also covers key concepts in cloud-native architectures, DevOps, and data engineering, which are cornerstones of modern architecture. In the fourth edition, Saurabh and Neelanjali also include insightful details on generative and agentic AI, including how to integrate agents with existing applications and put the right controls around the actions they take. These areas are becoming pivotal in the enterprise IT landscape, and solutions architects need to understand them to stay ahead.

I have been through this journey as a solutions architect and development team leader, and so has Saurabh. We always wished a handbook had been available to help us then. To fill that gap, Saurabh created this detailed book based on personal experiences and lessons, and it is a relatable read for anyone. I highly recommend you read this book and keep it as a handy reference, as it contains important nuggets of knowledge that will help you become a successful solutions architect and open up a new world of possibilities.

*Kamal Arora*

*Global Head, Partner Solutions Architecture, Stripe*

## About the authors

**Saurabh Shrivastava** is a technology leader, author, inventor, and public speaker with over 22 years of experience in the IT industry. He works at AWS as a Global Head of Solutions Architect and Forward Deploy Engineer, helping AWS customers and partners to design and modernize cloud and agentic AI solutions.

Saurabh has written multiple best-selling books, including *Generative AI for Software Developers*, *Solutions Architect Interview*, *Solutions Architect's Handbook*, and *AWS for Solutions Architects*. He has also written blog posts and white papers on advanced analytics, machine learning, generative AI, agentic AI, and cloud computing. He holds patents in cloud automation and has worked as a software engineering leader, software architect leader, enterprise solutions architect, and technology leader across Fortune 50 enterprises, start-ups, and global product and consulting organizations.

**Neelanjali Srivastav** has extensive experience in the software industry as a technology leader, product manager, and agile coach. She currently leads generative AI platforms at Aya Healthcare. Previously, she worked as a senior product manager at AWS, where she guided customers and partners using AWS database, analytics, and machine learning services.

Neelanjali is a co-author of *Solutions Architect's Handbook* and *AWS for Solutions Architects*. She has led teams of software engineers, solutions architects, and systems analysts that modernize enterprise systems and build new software products. Her practical experience helps readers understand the organizational and technical decisions behind successful architecture programs. Her experience includes enterprise application management, agile coaching, cloud service management, and technology integration across organizational change. She is dedicated to helping technology professionals learn, grow, and apply architecture practices to real business outcomes.

## About the reviewers

**Vipin Gupta** is a Principal Specialist Solutions Architect for Modernization and Agentic Transformation at AWS, with nearly 25 years of experience across global system integrators, financial services, and hyperscale cloud. He works with global system integrators and technology partners to reimagine mission-critical mainframe applications as cloud-native, agentic architectures, specializing in multi-agent collaboration.

**Parth Girish Patel** is a distinguished enterprise architect and AI leader at AWS with over two decades of experience in software engineering, strategic consulting, and digital transformation. Having previously led cloud strategy for Fortune 500 clients at Deloitte, he specializes in multi-cloud enterprise architecture and production-grade AI/ML systems, spanning NLP, computer vision, generative AI, and multi-agent workflows.

Focused on sustainable engineering, Parth designs resilient, high-performance architectures that balance compute efficiency, cost optimization, and environmental responsibility across the AI lifecycle for platforms serving millions of users. A frequent speaker at re:Invent, CloudX, and AI Engineer, he co-authored *Sustainable Cloud Development* (Packt) and *Optimizing Generative AI Workloads for Sustainability* (Apress/Springer Nature).

