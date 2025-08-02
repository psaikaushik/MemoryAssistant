# Vision-based Personal Memory Assistant

A prototype AI system that helps recall visual memories using images captured throughout the day. This POC demonstrates how wearable-like devices could assist with memory recall through natural language queries.

## Features

- **Periodic Image Capture**: Simulates wearable glasses by capturing images via webcam
- **Object Detection**: Uses YOLOv8 for real-time object detection and scene understanding
- **Natural Language Queries**: Ask questions like "When did I last see my keys?" or "Show me when I was working at my desk"
- **Memory Storage**: Structured storage with timestamps and metadata
- **Interactive Demo**: Web-based interface for querying and browsing memories

## Tech Stack

- **Vision**: YOLOv8 + OpenCV
- **NLP**: ChatGPT API + spaCy
- **Frontend**: Streamlit
- **Backend**: FastAPI
- **Database**: SQLite + FAISS (vector search)
- **Storage**: Local file system

## Quick Start

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   python -m spacy download en_core_web_sm
   ```

2. **Set up Environment Variables**:
   ```bash
   cp .env.example .env
   # Add your OpenAI API key to .env
   ```

3. **Run the Application**:
   ```bash
   streamlit run app.py
   ```

## Project Structure

```
MemoryAssistant/
├── app.py                 # Main Streamlit application
├── capture/               # Image capture system
│   ├── camera.py         # Webcam integration
│   └── scheduler.py      # Periodic capture logic
├── vision/               # Computer vision processing
│   ├── detector.py       # YOLO object detection
│   └── processor.py      # Scene understanding
├── memory/               # Memory storage and retrieval
│   ├── database.py       # SQLite database operations
│   ├── storage.py        # File storage management
│   └── query.py          # Natural language query processing
├── api/                  # ChatGPT API integration
│   └── openai_client.py  # OpenAI API wrapper
├── ui/                   # User interface components
│   └── components.py     # Streamlit UI components
├── config/               # Configuration files
│   └── settings.py       # Application settings
└── data/                 # Data storage
    ├── images/           # Captured images
    ├── database/         # SQLite database
    └── embeddings/       # Vector embeddings
```

## Usage

1. **Start Capture**: The system will automatically begin capturing images every 5 minutes
2. **Query Memories**: Use natural language to search through your visual memories
3. **Browse Gallery**: View all captured images with timestamps and descriptions

## Development Roadmap

- [x] Project setup and dependencies
- [ ] Image capture system
- [ ] Object detection pipeline
- [ ] Memory storage system
- [ ] Natural language query processing
- [ ] Web interface
- [ ] Demo and testing

## License

MIT License 