# ImageEngine
ImageEngine is a portable Windows desktop application that uses Pollinations AI API to generate images in different resolutions using Flux, Flux Turbo and ZImage models to generate high-quality text-to-image AI art. It features a user-friendly GUI, customizable generation parameters, and automatic image saving.

## Features

<img width="1078" height="676" alt="image" src="https://github.com/user-attachments/assets/f87aed8f-eb49-4a5e-ad7a-833357911a00" />

- **Model Selection**: Choose between different AI models (e.g., zimage, flux, turbo).
- **Prompt Engineering**: Easy-to-use text area for your creative prompts.
- **Aspect Ratio Control**: Square, Landscape (16:9, 4:3), and Portrait (9:16) options.
- **API Key Management**: Securely save your own Pollinations API key.
- **Auto-Save**: Generated images are automatically saved to the `Outputs` folder.
- **Manual Save**: Option to save a copy of the image to a custom location.
- **Preview**: Real-time image preview within the application.

## Installation

1. **Prerequisites**: Ensure you have Python installed (version 3.10 or higher recommended).
2. **Install**: Double-click `imageengine-install.bat`.
   - This script will automatically create a virtual environment (`imageengine`) and install all necessary dependencies (`requests`, `Pillow`) from `requirements.txt`.
   - Wait for the "Installation Complete!" message.

## Usage

1. **Run**: Double-click `imageengine-run.bat` to start the application.
2. **Setup API Key** (First Run):
   - You need a Pollinations.ai API Key.
   - Click the **"Get API Key"** button in the app (or visit `https://enter.pollinations.ai/`).
   - Copy your key and paste it into the **API Key** box at the top of the Controls panel.
   - The key will be saved locally to `config.txt` for future use.
3. **Generate**:
   - Select a Model.
   - Enter your prompt.
   - Choose an Aspect Ratio.
   - Click **Generate Image**.
4. **Output**:
   - The image will appear in the right panel.
   - It is automatically saved in the `Outputs` folder inside the project directory.
   - Click **Save Image Manually** if you want to save it elsewhere.

## Troubleshooting

- **"Virtual environment not found"**: Ensure you ran the `imageengine-install.bat` script first.
- **API Errors**: Verify your API key is correct and you have internet access. If the key is invalid, get a new one from the website.
