#!/bin/bash

# Start backend server
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python main.py &

# Serve frontend
cd ../frontend
python3 -m http.server 3000 &

echo "Smart Study Buddy is running!"
echo "Backend server: http://localhost:8000"
echo "Frontend: http://localhost:3000"