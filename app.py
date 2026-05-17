import PyPDF2
import os
import sqlite3
from flask import Flask, render_template, request, jsonify
from openai import OpenAI

app = Flask(__name__)
def init_db():

    conn = sqlite3.connect("chatbot.db")

    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS chats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sender TEXT,
            message TEXT
        )
    ''')

    conn.commit()

    conn.close()

init_db()
def save_chat(sender, message):

    conn = sqlite3.connect("chatbot.db")

    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO chats (sender, message) VALUES (?, ?)",
        (sender, message)
    )

    conn.commit()

    conn.close()
conversation_history = []
with open("knowledge_base.txt", "r") as file:
    company_knowledge = file.read()
def extract_pdf_text(pdf_path):


    text = ""

    with open(pdf_path, "rb") as file:

        reader = PyPDF2.PdfReader(file)

        for page in reader.pages:
            text += page.extract_text()

    return text

pdf_knowledge = extract_pdf_text("pdfs/company_info.pdf")

client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1",
    timeout=30
)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():

    try:

        user_message = request.json['message']

        # Save user message
        conversation_history.append({
            "role": "user",
            "content": user_message,
        })
        save_chat("User", user_message)

        response = client.chat.completions.create(

            model="llama-3.3-70b-versatile",

            messages=[

                # {
                #     "role": "system",
                #     "content": "You are a professional AI customer support assistant for a technology company."
                # }
                  {
    "role": "system",
    "content": f"""
    You are a professional AI customer support assistant.

    Use the following company information to answer customer questions:

   {company_knowledge}

   PDF Information:
   {pdf_knowledge} 

    If the answer is not available,
    politely say you don't know.
    """
}
                

            ] + conversation_history
        )

        bot_reply = response.choices[0].message.content

        # Save bot reply
        conversation_history.append({
            "role": "assistant",
            "content": bot_reply,
        })
        save_chat("Bot", bot_reply)

        return jsonify({
            "reply": bot_reply
        })

    except Exception as e:

        print(e)

        return jsonify({
            "reply": "Error: " + str(e)
        })

    except Exception as e:

        print(e)

        return jsonify({
            "reply": str(e)
        })

@app.route('/upload-pdf', methods=['POST'])
def upload_pdf():

    global pdf_knowledge

    try:

        pdf_file = request.files['pdf']

        save_path = os.path.join("pdfs", pdf_file.filename)

        pdf_file.save(save_path)

        pdf_knowledge = extract_pdf_text(save_path)

        return jsonify({
            "message": "PDF uploaded successfully!"
        })

    except Exception as e:

        return jsonify({
            "message": str(e)
        })
@app.route('/admin')
def admin():

    conn = sqlite3.connect("chatbot.db")

    cursor = conn.cursor()

    cursor.execute("SELECT * FROM chats")

    chats = cursor.fetchall()

    conn.close()

    return render_template("admin.html", chats=chats)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)