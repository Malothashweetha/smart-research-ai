import json
from app.core.config import settings
def demo_report(topic, kind):
    return {"introduction": f"{topic} is an important topic. This report provides a simple starting overview.",
      "key_points": [f"Understand the core ideas of {topic}.", "Learn the methods and tools involved.", "Review practical uses and limitations."],
      "detailed_explanation": f"This {kind.lower()} introduces {topic}, explains its main concepts and describes where it may be useful. Check trusted sources before relying on specific claims.",
      "advantages": ["Can help solve practical problems.", "May improve efficiency.", "Can support learning and innovation."],
      "disadvantages": ["May need time and resources.", "Quality depends on implementation.", "There may be privacy or reliability concerns."],
      "applications": ["Education", "Business", "Research and development"],
      "conclusion": f"{topic} has useful possibilities, but its benefits and limitations should both be considered.",
      "follow_up_questions": [f"What are the main parts of {topic}?", f"What are real examples of {topic}?", f"What challenges affect {topic}?"],
      "mode": "demo"}
def research(topic, kind):
    if not settings.ai_api_key: return demo_report(topic, kind)
    try:
        from openai import OpenAI
        client = OpenAI(api_key=settings.ai_api_key)
        prompt = f"Research {topic} in this style: {kind}. Return JSON with introduction, key_points, detailed_explanation, advantages, disadvantages, applications, conclusion, follow_up_questions. Do not invent citations."
        result = client.chat.completions.create(model=settings.ai_model, response_format={"type":"json_object"}, messages=[{"role":"user","content":prompt}])
        data = json.loads(result.choices[0].message.content); data["mode"]="ai"; return data
    except Exception:
        data=demo_report(topic,kind); data["mode"]="demo_fallback"; return data
def summarize(text, kind):
    if not settings.ai_api_key:
        sentences=[x.strip() for x in text.replace("\n"," ").split(".") if x.strip()]
        if kind=="Bullet-point summary": result="\n".join("• "+x for x in sentences[:8])
        elif kind=="Short summary": result=". ".join(sentences[:2])+"."
        else: result=". ".join(sentences[:6])+"."
        return {"summary":result,"mode":"demo"}
    try:
        from openai import OpenAI
        client=OpenAI(api_key=settings.ai_api_key)
        response=client.chat.completions.create(model=settings.ai_model,messages=[{"role":"system","content":"Summarize only information in the supplied text."},{"role":"user","content":f"Create a {kind} of this text:\n{text}"}])
        return {"summary":response.choices[0].message.content,"mode":"ai"}
    except Exception: return {"summary":"AI provider unavailable. Please try again or use demo mode.","mode":"error"}
