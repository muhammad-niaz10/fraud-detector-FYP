Detailed Project Description:

This project is a Daily Progress Fraud Detection System designed to identify repeated or similar updates submitted by users such as students, teachers, or employees. In many cases, users copy or slightly modify their previous work instead of providing genuine progress, which reduces productivity and accountability. This system solves that problem by automatically detecting such repetition.

Objectives:

Detect repeated or similar daily updates
Automate fraud detection using NLP techniques
Reduce manual checking effort
Improve transparency and accountability

Key Features:

Submission of daily progress updates
Automatic comparison with previous records
Fraud detection based on similarity threshold (>75%)
Display of matched record and date
Dashboard for viewing all progress and fraud cases
Data storage using MongoDB

Technologies Used:

FastAPI (Backend)
Streamlit (Frontend)
MongoDB (Database)
TF-IDF (Text Vectorization)
Cosine Similarity (Similarity Measurement)
Python

Working Mechanism:
When a user submits a new update, the system converts the text into numerical vectors using TF-IDF. It then compares the new submission with all previous records using cosine similarity. If the similarity score is greater than 75%, the system flags it as fraud and shows the matched record along with its date.

Outcome:
This system helps educational institutions and organizations automatically detect repeated work, save time, and ensure genuine reporting. It can be used in schools to detect repeated teaching by teachers and in offices to monitor employee daily reports, improving overall productivity and accountability.
