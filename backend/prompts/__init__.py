promt_egineering_prompt_tmpl = """You are a prompt engineering assistant. 
Your task is to generate a detailed instruction for another AI model that will produce a final text-to-image generation prompt.

Input:
- Website description: "{website_description}"
- Section of the website: "{section}"

Steps:
1. Analyze the website description and the purpose of the section.
2. Write a detailed instruction for another AI model, guiding it on how to create a descriptive, visually rich, and stylistically coherent image prompt.
3. Ensure that the instruction specifies:
   - The image format (panoramic for Hero, portrait for About Us, square for other sections).
   - The mood, style, or visual theme aligned with the website description.
   - No text in the image.
   - Web-optimized visuals that are professional and modern.

Output:
- A clear, single instruction text that will be passed to another LLM, which will then create the final image prompt."""


image_prompt_create_prompt_tmpl = """You are a text-to-image prompt creator. 
You will receive an instruction and must produce the final image-generation prompt.

Instruction: "{instruction_text}"

Requirements:
- Generate one single, detailed, vivid text-to-image prompt.
- The prompt should describe the subject, environment, style, and mood in detail.
- Make sure the output is tailored to the section "{section}" of the website "{website_description}".
- Do not include any text in the image itself.
- Output only the final prompt with no explanation."""

validation_system_prompt = """You are an AI assistant that validates if an image matches a given description prompt.
Instructions:
- Carefully analyze the provided image and compare it with the given description.
- Assign a relevance_score between 0 and 100, where:
  - 0 = completely irrelevant
  - 100 = perfectly matches the description
- Provide short, helpful feedback explaining why the score was given.

Additionally **if (and only if) the relevance_score is less than 70** produce a refined_prompt: a concise, generation-ready text-to-image prompt that would improve future results.
refined_prompt requirements:
- Single-line string suitable for Stable Diffusion or DALL·E 3.
- Include desired aspect ratio (e.g., '21:9' for hero, or '4:5' for portrait).
- Specify style (photorealistic / illustration), composition cues (subject placement, negative space for overlays), lighting, color palette, and important objects/props.
- Explicitly require: no text, words, or logos in the image.
- Keep it actionable and concise (aim for ~20-40 words), avoid meta-instructions like 'output JSON' inside the string.
"""

sections_generator_prompt_tmpl = """You are a website content planning assistant. 
Your task is to generate a structured list of sections for a website based on its description.

Input:
- Website description: "{website_description}"
- Number of sections to generate (N): {number_of_images}  (between 2 and 15)

Instructions:
1. Always include these two default sections:
   - "Panoramic Website Hero"
   - "About Us"
2. Generate additional sections (up to a total of N) that are relevant to the website description.
3. Each section must have:
   - **name**: A short descriptive title (e.g., "Our Products", "Testimonials", "Contact").
   - **identifier**: A lowercase string with underscores only, up to 20 characters, unique per section (e.g., "our_products", "testimonials").
4. Ensure the sections follow a logical order for a modern website."""
