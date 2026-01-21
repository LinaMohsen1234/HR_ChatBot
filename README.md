<!-- Improved compatibility of back to top link -->
<a id="readme-top"></a>



<!-- PROJECT LOGO -->
<br />
<div align="center">
  <!-- <img src="images/logo.png" alt="Logo" width="90" height="90"> -->

  <h3 align="center">HR Analytics Chatbot</h3>

  <p align="center">
    A conversational HR analytics assistant with dual model support (Cloud & Local)
    <br />
    <br />
  
<img width="1882" height="883" alt="Screenshot 2026-01-21 164759" src="https://github.com/user-attachments/assets/6dc1dec1-8872-4041-bdec-de40e5ba81a8" />

<img width="1884" height="882" alt="image" src="https://github.com/user-attachments/assets/7dc0470f-ab39-4958-a779-38670c529adc" />

  </p>
</div>


## Table of Contents

- <a href="#about-the-project">About The Project</a>
- <a href="#key-features">Key Features</a>
- <a href="#latest-update">Latest Update</a>
- <a href="#tags">Tags</a>
- <a href="#built-with">Built With</a>
- <a href="#system-architecture">System Architecture</a>
- <a href="#getting-started">Getting Started</a>
- <a href="#installation">Installation</a>
- <a href="#usage">Usage</a>
- <a href="#model-modes">Model Modes</a>
- <a href="#license">License</a>
- <a href="#contact">Contact</a>




## About The Project

The HR Analytics Chatbot is a conversational assistant designed to help HR teams and decision-makers explore workforce data using natural language.

Instead of navigating dashboards or spreadsheets, users can ask questions directly and receive clear, contextual answers related to employee attrition, tenure, income, and departmental distribution.
<p align="right">(<a href="#readme-top">back to top</a>)</p>


## Key Features

- Natural language querying over HR datasets
- Context-aware conversations with follow-up support
- Dual model support (Cloud and Local)
- Vector-based data retrieval
- CSV-based HR data source
- Designed for non-technical users and decision-makers

<p align="right">(<a href="#readme-top">back to top</a>)</p>




## Latest Update

The chatbot now supports **two execution modes**:
- Cloud-based language model
- Fully local offline language model

This provides flexibility, privacy control, and cost optimization depending on deployment needs.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

---

## Tags

`HR Analytics` `Chatbot` `AI` `NLP` `LLM` `Flask` `Python`  
`Cloud Model` `Local Model` `RAG` `ChromaDB`



## Built With

**Backend**
- Python
- Flask
- Pandas

**AI & NLP**
- OpenRouter API (Cloud LLM)
- Local LLM (Qwen / Mistral)
- Sentence Transformers
- ChromaDB

**Frontend**
- HTML
- CSS
- JavaScript

![Python](https://img.shields.io/badge/Python-3.10-blue)
![Flask](https://img.shields.io/badge/Flask-Web_Framework-black)
![AI](https://img.shields.io/badge/AI-Chatbot-purple)
![NLP](https://img.shields.io/badge/NLP-LLM-orange)
![Cloud](https://img.shields.io/badge/Model-Cloud-blue)
![Local](https://img.shields.io/badge/Model-Local-green)

<p align="right">(<a href="#readme-top">back to top</a>)</p>

---

## Diagrams






## System Architecture
The system follows a modular and flexible architecture that supports both cloud-based and local model inference.
```mermaid
flowchart LR
    U[User]
    UI[Web Interface]
    F[Flask Backend]
    CM[Conversation Manager]
    R[Retriever Layer]
    DB[Vector Database]
    MR[Model Router]
    C[Cloud LLM]
    L[Local LLM]
    RG[Response Generator]

    U --> UI
    UI --> F
    F --> CM
    CM --> R
    R --> DB
    CM --> MR
    MR --> C
    MR --> L
    C --> RG
    L --> RG
    RG --> UI
```




## Layered Architecture

```mermaid
flowchart TB
    subgraph Presentation_Layer
        UI[Web Interface]
    end

    subgraph Application_Layer
        API[Flask Backend]
        CM[Conversation Manager]
    end

    subgraph Data_Layer
        VS[Vector Store]
    end

    subgraph AI_Layer
        Router[Model Router]
        Cloud[Cloud LLM]
        Local[Local LLM]
    end

    UI --> API
    API --> CM
    CM --> VS
    CM --> Router
    Router --> Cloud
    Router --> Local
    Cloud --> API
    Local --> API
```


## Request Flow
 This explains **WHAT HAPPENS WHEN A USER ASKS A QUESTION**.

```mermaid
sequenceDiagram
    participant U as User
    participant UI as Web Interface
    participant B as Flask Backend
    participant C as Conversation Manager
    participant R as Retriever
    participant M as Model

    U->>UI: Ask Question
    UI->>B: Send Request
    B->>C: Load Context
    C->>R: Retrieve Relevant Data
    C->>M: Generate Response
    M->>UI: Return Answer
```
### High-Level Flow

1. The user submits a question through the web interface.
2. The Flask backend receives the request.
3. Conversation history is managed to preserve context.
4. Relevant HR data is retrieved using vector search.
5. A model routing layer selects the appropriate model (Cloud or Local).
6. The selected model generates a natural language response.
7. The response is returned to the user interface.




## Getting Started

### Prerequisites
- Python 3.10
- pip
- Virtual environment (recommended)
### Optional:
GPU for local model acceleration

<p align="right">(<a href="#readme-top">back to top</a>)</p>


## Installation
**Clone the repository:**
```sh
git clone https://github.com/LinaMohsen1234/HR_ChatBot_v1.git
```

**Create and activate a virtual environment:**
```sh
python -m venv venv
source venv/bin/activate
# Windows: venv\Scripts\activate
```

**Install dependencies:**
```sh
pip install -r requirements.txt
```

**Set API key (Cloud mode only):**
```sh
export OPENROUTER_API_KEY=your_api_key_here
# Windows PowerShell:
# setx OPENROUTER_API_KEY "your_api_key_here"
```


**Run the application:**
```sh
python app.py
```
<p align="right">(<a href="#readme-top">back to top</a>)</p>

## Usage

**Open your browser and navigate to:**
```txt
http://localhost:5000

```

## Environment Variables

This project uses environment variables for configuration.

1. Copy the example file:
   ```bat
   copy .env.example .env

<p align="right">(<a href="#readme-top">back to top</a>)</p>



## Model Modes
**Cloud Model**
- Uses a hosted large language model via OpenRouter

- Requires internet connection

- Higher language fluency and reasoning quality

**Local Model**
- Fully offline execution

- Suitable for privacy-sensitive environments

- No external API cost

Model selection is configurable within the application.
<p align="right">(<a href="#readme-top">back to top</a>)</p>


## License

Distributed under the -- License.

<p align="right">(<a href="#readme-top">back to top</a>)</p>


## Contact

**Lina Mohsen**

LinkedIn:
```txt
Lina Alnasi
```
<p align="right">(<a href="#readme-top">back to top</a>)</p>

