from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()  # reads GOOGLE_API_KEY from .env

llm = ChatGoogleGenerativeAI(model="gemini-3.8-flash")
response = llm.invoke("In two lines, what causes a database connection timeout?")
print(response.text)