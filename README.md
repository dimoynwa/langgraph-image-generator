# 🖼️ Website Image Generator
An intelligent web app built with **LangGraph**, **FastAPI**, and **Streamlit** that generates website-ready images based on a given description and desired number of images.

This project demonstrates the integration of **language-based workflow orchestration (LangGraph)** with a FastAPI backend and a Streamlit frontend for an interactive user experience.

---
## 🚀 Tech Stack
| Component           | Technology                            |
| ------------------- | ------------------------------------- |
| **Language**        | Python 3.13.5                         |
| **Package Manager** | [uv](https://github.com/astral-sh/uv) |
| **Backend**         | FastAPI (served via `backend/app.py`) |
| **Frontend**        | Streamlit (served via `ui/app.py`)    |
| **AI Workflow**     | LangGraph                             |
---
## 📁 Project Structure
```
├── backend/
│   ├── app.py              # FastAPI entry point
│   ├── ...                 # API routes, LangGraph logic, models, etc.
│
├── ui/
│   ├── app.py              # Streamlit frontend entry point
│   ├── ...                 # Frontend components and layout
│
├── README.md
└── requirements.txt or pyproject.toml (managed by uv)
```
---
## ⚙️ Installation & Setup

1. Install dependencies with **uv**
```uv sync```
2. Run the Backend (**FastAPI**)
```uv run backend/app.py```
    >The backend will start on http://localhost:8000

3. Run the Frontend (**Streamlit**)
```streamlit run ui/app.py```
    >The frontend will open automatically in your browser on http://localhost:8501

---
## 🧩 API Endpoints
All API endpoints are served from the FastAPI backend running at `http://localhost:8000.`

>💡 Note:
A Postman collection is included in the project to help you easily explore and test the available API endpoints.
You can import it directly into Postman and start sending requests without manual setup.

1. Create a New Session

    **Endpoint**:
    POST http://localhost:8000/session

    **Description**:
    Creates a new image generation session.
    You provide a website description and the number of images you want to generate.
    The API responds with a unique session ID and the generated image filenames.
    **Request Body (JSON)**:
    ```
    {
        "website_description": "A modern portfolio site for a freelance designer",
        "number_of_images": 3
    }
    ```
    **Response (JSON)**:
    ```
    {
        "session_id": "a8f3c27e-98b9-4b52-a5de-7b73a6c9f5d3",
        "number_of_images": 3,
        "images": [
            "hero",
            "about_us",
            "latest_news"
        ]
    }
    ```
2. Retrieve an Existing Session
    **Endpoint**:
    GET http://localhost:8000/session/<session_id>

    **Description**:
    Fetch details for an existing session, including the number of images and their filenames.

    **Example Request**:
    ```GET http://localhost:8000/session/a8f3c27e-98b9-4b52-a5de-7b73a6c9f5d3```
    **Response (JSON)**:
    ```
    {
        "session_id": "a8f3c27e-98b9-4b52-a5de-7b73a6c9f5d3",
        "number_of_images": 3,
        "images": [
             "hero",
             "about_us",
             "latest_news"
        ]
    }
    ```

3. Fetch a Generated Image
    **Endpoint**:
    ```GET http://localhost:8000/session/<session_id>/files/<image_name>```

    **Description**:
    Returns the binary image file (`image/png`) for a given session and image name.

    **Example Request**:
    ```GET http://localhost:8000/session/a8f3c27e-98b9-4b52-a5de-7b73a6c9f5d3/files/about_us```
    **Response**:

    - Content-Type: image/png
    - Returns the raw image file.
4. Generate Image (**Just for test**)
    **Endpoint**:
    ```POST http://localhost:8000/generate-image```

    **Description**:
    Generates an image based on `website_description` and `section`.
    Returns the binary image file (`image/png`) for a given session and image name.

    **Request Body (JSON)**:
    ```
    {
        "website_description": "A modern portfolio site for a freelance designer",
        "section": "website hero"
    }
    ```
    **Response**:

    - Content-Type: image/png
    - Returns the raw image file.
---
## ⚙️ Configuration

The backend of this project uses environment variables stored in a `.env` file to manage API keys and configuration details securely.
This file is not included in the repository for security reasons — you’ll need to create your own before running the backend.

### 🧾 Environment Setup

Create a `.env` file inside the `backend/` folder with the following structure:
```
# .env (example)
OPENAI_API_KEY=<your_openai_api_key>
HF_TOKEN=<your_huggingface_token>
LANGCHAIN_API_KEY=<your_langchain_api_key>
LANGCHAIN_PROJECT=<your_langchain_project_name>
LANGCHAIN_TRACING_V2=<true_or_false>
TAVILY_API_KEY=<your_tavily_api_key>
GROQ_API_KEY=<your_groq_api_key>
```
### 🔑 API Keys Used
| Variable                 | Description                                                    |
| ------------------------ | -------------------------------------------------------------- |
| **OPENAI_API_KEY**       | Used to access OpenAI models for text and image generation.    |
| **HF_TOKEN**             | Hugging Face access token for model loading or inference.      |
| **LANGCHAIN_API_KEY**    | Required for LangChain or LangGraph tracing and orchestration. |
| **LANGCHAIN_PROJECT**    | Optional project name for LangChain tracing dashboard.         |
| **LANGCHAIN_TRACING_V2** | Enables/disables LangChain tracing v2 for debugging.           |
| **TAVILY_API_KEY**       | Token for Tavily (if used for search or data enrichment).      |
| **GROQ_API_KEY**         | API key for Groq API acceleration or inference services.       |

>⚠️ Important Notes
> - Never commit your .env file or share your keys publicly.
> - Make sure the .env file is included in your .gitignore.
You can use tools like python-dotenv
 to automatically load environment variables.
If you deploy the app (e.g., on Render, Railway, or Vercel), set these environment variables in the platform’s configuration dashboard.

### 🧠 Project Configuration
In addition to environment variables, the backend uses a dedicated `app_config.ini` file (located in `/backend/`) to define configuration values for each **LangGraph node** in the image generation workflow.

This configuration file allows flexible control over the models, providers, and parameters used by each node, without modifying the source code.

#### 📄 Location
```/backend/app_config.ini```

#### 🧩 Example Configuration
```
[PromptEngineeringNode]
llm_class=openai
model=gpt-4.1
temperature=0.7

[ImagePromptCreatorNode]
llm_class=groq
model=Gemma2-9b-It
temperature=0.9

[GenerateImageNode]
# Either openai or stable_diffusion (requires a powerful local GPU)
image_generator=openai
# dalle-e-2, dall-e-3 or gpt-image-1 for OpenAI
# or Stable Diffusion model name for local generation
model=dall-e-2

[ValidateImageNode]
llm_class=openai
model=gpt-4.1
temperature=0.7
# Alternative configuration example:
# llm_class=ollama
# model=gemma:7b
# temperature=0

[ValidImageGate]
# Threshold for filtering low-quality or mismatched images (0–100)
# Recommended: keep low for local Stable Diffusion
validation_score_threshold=20
```
#### ⚙️ How It Works
Each section in `app_config.ini` corresponds to a LangGraph node in the workflow:
| Node                       | Purpose                                                      | Config Highlights                                                 |
| -------------------------- | ------------------------------------------------------------ | ----------------------------------------------------------------- |
| **PromptEngineeringNode**  | Generates refined prompts from the website description.      | Uses an LLM (e.g., `openai:gpt-4.1`) with a balanced temperature. |
| **ImagePromptCreatorNode** | Converts textual ideas into specific image prompts.          | Can use faster or alternative models like Groq (`Gemma2-9b-It`).  |
| **GenerateImageNode**      | Produces actual images based on the prompts.                 | Supports **OpenAI DALL·E** or **Stable Diffusion**.               |
| **ValidateImageNode**      | Evaluates the relevance and quality of generated images.     | Can run with OpenAI or local models.                              |
| **ValidImageGate**         | Filters images by validation score before returning results. | Adjustable threshold to control output strictness.                |
#### 🧭 Customization Tips

You can experiment with different models or providers (e.g., `ollama`, or `groq`) by editing this file.

Avoid mixing incompatible providers (e.g., `stable_diffusion` with non-image models).

Changes in this file take effect on the next backend restart — no code changes required.

---
## ⚠️ SUPER IMPORTANT NOTE — Stable Diffusion Usage

> 🚨 Running with **Stable Diffusion** requires extremely powerful **GPU hardware**.
Local generation with **StableDiffusionPipeline** from Hugging Face demands high VRAM (≥16GB) and strong GPU compute capabilities (e.g., NVIDIA A100 / RTX 4090).

- On local machines without a strong GPU, the app may crash, timeout, or fail to generate images.

- For those cases, it is strongly recommended to use OpenAI’s image generation models instead.

- If you still wish to experiment with Stable Diffusion, a **Google Colab** Notebook is provided in the project for easy execution in a GPU-powered environment.

📘 **Colab Notebook**: Included in the repository under
```[Geneate Images with Stable Diffusion](./Generate_Images_Stable_Diffusion.ipynb)```
This notebook demonstrates how to:
- Set up the Hugging Face StableDiffusionPipeline
- Authenticate using your Hugging Face token
- Generate images compatible with your backend workflow

# 🧮 LangGraph Structure
The project leverages **LangGraph** to orchestrate multiple intelligent nodes that collaborate to generate and validate website-specific images.
The workflow is divided into two levels:

1. **Main Graph** – manages the overall generation for all requested images.

2. **Subgraph (SectionGraph)** – handles the process of generating and validating a single image.

Below is an overview of the subgraph, which forms the core logic of the image generation pipeline.

---
## 🧩 Subgraph: `SectionGraph`
Each subgraph run corresponds to generating **one complete image** from the given website description.
It passes through four main nodes — from prompt refinement to validation — with feedback loops for low-quality results.

**State Definition**:
```
class SectionGraphState(TypedDict):
    # Input
    website_description: str
    section: str
    instruction_text: str
    image_generation_prompt: str
    validation_result: ValidationResult
    # Output
    image: Image
```

### ⚙️ **Nodes Overview**
| Step | Node Name                | Class                    | Description                                                                                                                                                                   |
| ---- | ------------------------ | ------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1    | **prompt_engineer**      | `PromptEngineeringNode`  | Generates an `instruction_text` that guides another LLM to craft a high-quality text-to-image prompt.                                                                         |
| 2    | **image_prompt_creator** | `ImagePromptCreatorNode` | Uses the `website_description`, `section`, and `instruction_text` to generate a detailed image prompt optimized for Stable Diffusion or DALL·E.                               |
| 3    | **generate_image**       | `GenerateImageNode`      | Calls the configured image generator (`openai` or `stable_diffusion`) to produce the image from the generated prompt.                                                         |
| 4    | **validate_relevancy**   | `ValidateImageNode`      | Evaluates the generated image for its **relevance** to the original description using an LLM. Returns a `relevance_score` (0–100), feedback, and optionally a refined prompt. |

🔁 **Feedback Loop**
During the validation step, the system intelligently decides whether to regenerate the image:

If `relevance_score >= validation_score_threshold` → The image is accepted and returned.

If `relevance_score < validation_score_threshold` → The graph loops back to the generate_image node, using the refined prompt from the validator.

This iterative process continues until a sufficiently relevant image is produced or a maximum retry limit is reached.

This **SectionGraph** acts as a reusable subcomponent of the main LangGraph workflow, ensuring that each image generation task is self-contained, validated, and optimized before being aggregated into the final session result.

![Subgraph structure](./assets/section_subgraph.png)

---

## 🌐 Main Graph Overview
The Main Graph manages one complete session of image generation, starting from a user’s input through the API (`website_description` and `number_of_images`) and coordinating all subgraph executions.

**Input**:
```
{
  "website_description": "Text describing the website concept",
  "number_of_images": 3
}
```
**Nodes**:
| Step | Node Name               | Class                   | Description                                                                                                                                                                                                    |
| ---- | ----------------------- | ----------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1    | **generate_session_id** | `GenerateSessionIdNode` | Creates a unique session identifier using a random UUID. This ID is used to organize and retrieve generated images.                                                                                            |
| 2    | **create_sections**     | `CreateSectionsNode`    | Uses an LLM to divide the website into logical sections based on the input description and desired number of images. Always ensures the inclusion of **"Panoramic Website Hero"** and **"About Us"** sections. |
| 3    | **image_gen_worker**    | `ImageGeneratorWorker`  | Implements an **Orchestrator–Worker agentic pattern** using the **Send API** in LangGraph. For each section, it calls the **`SectionGraph`** (subgraph) to generate and validate one image.                    |


### 🧠 Workflow Summary
1. The `GenerateSessionIdNode` initializes a new session and creates a dedicated storage folder: ```/Images/<session_id>/```

2. The `CreateSectionsNode` analyzes the website description and determines the thematic layout — one section per image to be generated.

3. The `ImageGeneratorWorker` runs multiple SectionGraph instances (in **parallel**), generating validated images for each section.

4. Once all images are generated, the main graph aggregates:
    - The session_id
    - The number_of_images

    A list of generated image filenames
    and returns them to the FastAPI backend for delivery through the `/session` API.
![Main Graph structure](./assets/main_graph.png)

---

# 🖥️ Frontend Screenshots

The frontend of the app is built with Streamlit, providing an interactive interface to generate images from your website description.

1. Homepage / Input Form

    Users can enter the website description and number of images to generate.
    
    ![Home Page](./assets/home_page.png)

2. Generated Images Gallery
    Displays all generated images and the response from the backend with the session ID for download.

    ![Content Page](./assets/generate_images_page_1.png)

    ![Content Page](./assets/generate_images_page_2.png)

    Second example:
    ![Home](./assets/generated_bakery_home.png)
    ![Loading](./assets/generated_bakery_loading.png)
    ![Content](./assets/generated_bakery_content_1.png)
    ![Content](./assets/generated_bakery_content_2.png)

# 🔍 Application Tracing with Langsmith
To help monitor and debug the application, this project integrates **Langsmith tracing** (via `LANGCHAIN_TRACING_V2`).

Each execution of the LangGraph workflow is tracked with a **unique tracing ID**, allowing you to inspect:
- Node execution order and timing

- Input and output state for each node

- Validation scores and refined prompts for generated images

Here I am providing simple tracing for one of the sessions:
```https://smith.langchain.com/public/3c9a4c53-6cef-43a2-9005-93c4a33aa671/r```