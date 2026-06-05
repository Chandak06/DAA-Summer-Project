Educational Response Engine

Purpose:
Provide AI-generated educational assistance for students.

Features:
1. Explanation Generator
2. Hint Generator
3. Example Generator
4. Wrong Answer Explainer
5. Prompt Optimization
6. Fallback Responses

AI Engine:
Ollama + Gemma 3

Input:
- Topic
- Question
- Student Answer
- Correct Answer
- Confidence Level

Output:
- Explanation
- Hint
- Example
- Error Feedback


=========================================================================================================


Prompt 1:
Explain Stack.

Observation:
Response was detailed and accurate but too long for an educational assistant. Not suitable for quick learning support.

------------------------------------------------

Prompt 2:
Explain Stack for a first-year engineering student. Mention LIFO and give one real-world example. Keep the answer under 100 words.

Observation:
Response was concise and mentioned LIFO, but the explanation was too short and lacked depth.

------------------------------------------------

Prompt 3:
You are a Data Structures tutor. Explain Stack. Rules: Mention the definition, mention LIFO, give one real-world example, use simple language, and keep the answer under 100 words.

Observation:
Response was structured, beginner-friendly, included LIFO, and provided a real-world example. Best balance between accuracy and simplicity.

------------------------------------------------

Best Prompt:
Prompt 3

Reason:
- Follows instructions properly
- Educationally useful
- Beginner friendly
- Includes key concept (LIFO)
- Gives an example
- Suitable for project use


======================================================================================================


