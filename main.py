import sys
sys.path.insert(0, 'src')  # 맨 위!
import os
from dotenv import load_dotenv
load_dotenv()
# --- 여기에 디버그 코드 추가 ---
print(f"DEBUG: Loaded OPENAI_API_KEY (first 5 chars): {os.getenv('OPENAI_API_KEY')[:5] if os.getenv('OPENAI_API_KEY') else 'Not loaded'}")
# ------------------------------
from counselor import MindBridgeCounselor


from dotenv import load_dotenv

# .env 파일 로드
load_dotenv()

from counselor import MindBridgeCounselor

def main():
    print("\n" + "="*60)
    print("🧠 MindBridge 상담 AI")
    print("="*60)
    
    counselor = MindBridgeCounselor()
    
    print("\n상담사: 안녕하세요. MindBridge입니다.")
    print("상담사: 요즘 무엇이 가장 힘드신가요?")
    print("(종료: '끝' 입력)\n")
    
    while True:
        user_input = input("당신: ").strip()
        
        if user_input in ["끝", "quit", "exit"]:
            print("\n상담사: 상담해주셔서 감사합니다. 안녕히세요.")
            break
        
        if not user_input:
            continue
        
        result = counselor.consult(user_input)
        
        print("\n" + "-"*60)
        print("상담사:", result['response'])
        print("-"*60)
        
        if result['is_risk']:
            print("[긴급] 상담을 종료합니다.")
            break

if __name__ == "__main__":
    main()
