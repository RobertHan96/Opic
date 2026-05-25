# -*- coding: utf-8 -*-
"""
엄마의 세 가지 직장 선택지별 급여 및 금융 가치 시뮬레이터
- 만 60세 도달로 인한 국민연금 면제 반영
- 4대보험 요율 적용 (2026년 기준)
  * 건강보험: 3.545% (근로자 부담분)
  * 장기요양보험: 건강보험료의 12.95%
  * 고용보험: 0.9%
  * 국민연금: 0% (만 60세 이상 직장가입자 제외)
- 소득세/지방세: 국세청 간이세액표 기반 근사 계산 (1인 가구 기준)
"""

def calculate_net_salary(monthly_gross, is_public_institution=True):
    if not is_public_institution:
        # 사적 계약 베이비시터: 세금 및 4대보험 미신고/미가입 가정
        return {
            "gross": monthly_gross,
            "national_pension": 0,
            "health_insurance": 0,
            "long_term_care": 0,
            "employment_insurance": 0,
            "income_tax": 0,
            "local_income_tax": 0,
            "total_deduction": 0,
            "net": monthly_gross
        }
    
    # 4대보험 요율 (2026년 기준)
    health_rate = 0.03545
    care_rate = 0.1295
    employment_rate = 0.009
    
    # 국민연금: 만 60세 이상은 직장가입 당연대상 제외 (0원)
    national_pension = 0
    
    health = int(monthly_gross * health_rate)
    care = int(health * care_rate)
    employment = int(monthly_gross * employment_rate)
    
    # 소득세 (간이세액표 기반 대략적 계산: 1인 가구 기준)
    # 월 213만원 선은 약 17,000원, 월 250만원 선은 약 28,000원 수준
    if monthly_gross < 1500000:
        income_tax = 0
    elif monthly_gross < 2200000:
        income_tax = 17500
    elif monthly_gross < 2600000:
        income_tax = 30500
    else:
        income_tax = 45000
        
    local_tax = int(income_tax * 0.1)
    
    total_deduction = national_pension + health + care + employment + income_tax + local_tax
    net_salary = monthly_gross - total_deduction
    
    return {
        "gross": monthly_gross,
        "national_pension": national_pension,
        "health_insurance": health,
        "long_term_care": care,
        "employment_insurance": employment,
        "income_tax": income_tax,
        "local_income_tax": local_tax,
        "total_deduction": total_deduction,
        "net": net_salary
    }

def calculate_dsr_mortgage_limit(annual_income, interest_rate=0.04, term_years=30):
    """
    DSR 40% 기준 최대 주택담보대출 한도 계산 (원리금균등분할상환 가정)
    기타 부채가 없다는 가정 하에 계산
    """
    if annual_income == 0:
        return 0
        
    # 연간 허용 원리금 상환액 (DSR 40%)
    annual_limit = annual_income * 0.4
    monthly_limit = annual_limit / 12
    
    # 월 이자율 및 총 상환 횟수
    r = interest_rate / 12
    n = term_years * 12
    
    # PMT 역산 공식: P = PMT * ((1+r)^n - 1) / (r * (1+r)^n)
    multiplier = ((1 + r)**n - 1) / (r * (1 + r)**n)
    max_loan = monthly_limit * multiplier
    
    return int(max_loan)

def print_result(name, res, annual_welfare=0, taxi_cost_monthly=0, years=1):
    monthly_net = res["net"] - taxi_cost_monthly
    annual_net = monthly_net * 12 + annual_welfare
    
    # 퇴직금 계산
    has_severance = name != "선택지 3. 베이비시터"
    severance = (res["gross"] * years) if has_severance else 0
    
    # 실업급여 가치
    potential_unemployment_benefit = 10020000 if (has_severance and years >= 1) else 0
    
    total_financial_value = (annual_net * years) + severance
    
    # DSR 기반 대출 한도 계산 (공공기관은 증빙소득 100%, 베이비시터는 신용카드 등 인정소득 1500만원 가정 시)
    if name == "선택지 3. 베이비시터":
        # 베이비시터는 소득 증빙이 안 되어 추정소득 1,500만 원 수준으로 평가된다고 가정
        dsr_income = 15000000 
        loan_limit = calculate_dsr_mortgage_limit(dsr_income)
        note = " (비공식 소득으로 소득 증빙 불가, 신용카드 등 추정소득 1,500만원 평가 가정 시)"
    elif "올림픽공원" in name:
        dsr_income = res["gross"] * 12
        loan_limit = calculate_dsr_mortgage_limit(dsr_income)
        note = " (증빙소득 100% 인정)"
    else: # 예술의전당
        dsr_income = res["gross"] * 12
        loan_limit = calculate_dsr_mortgage_limit(dsr_income)
        note = " (증빙소득 100% 인정)"
        
    print(f"=== {name} (근속연수: {years}년) ===")
    print(f"  * 월 세전 급여: {res['gross']:,} 원 (연봉 환산: {res['gross']*12:,} 원)")
    print(f"  * 월 순실수령: {res['net']:,} 원")
    if taxi_cost_monthly > 0:
        print(f"    - 야간 교통비 리스크 차감 (-{taxi_cost_monthly:,}원): {monthly_net:,} 원")
    print(f"  * 연간 실수령 합계: {annual_net:,} 원 (복지포인트 등 {annual_welfare:,}원 포함)")
    print(f"  * {years}년 퇴직금: {severance:,} 원")
    print(f"  * [누적 실수령 + 퇴직금]: {total_financial_value:,} 원")
    if potential_unemployment_benefit > 0:
        print(f"  * [종합 재무 가치 (실수령+퇴직금+실업급여)]: {total_financial_value + potential_unemployment_benefit:,} 원")
    print(f"  * DSR 40% 기준 최대 주담대 한도: {loan_limit:,} 원{note}")
    print()

if __name__ == "__main__":
    # 1. 올림픽공원 / 한국체육산업개발 (연봉 2560만원 기본급 가정 -> 월 약 213.3만원)
    olympic_monthly = int(25600000 / 12)
    olympic_res = calculate_net_salary(olympic_monthly, is_public_institution=True)
    
    # 2. 예술의전당 (연봉 3000만원 기본급 가정 -> 월 약 250만원)
    sac_monthly = int(30000000 / 12)
    sac_res = calculate_net_salary(sac_monthly, is_public_institution=True)
    
    # 예술의전당 보수적 기준 (월급 240만원 공고 기준)
    sac_conservative_monthly = 2400000
    sac_cons_res = calculate_net_salary(sac_conservative_monthly, is_public_institution=True)
    
    # 3. 베이비시터 (월 300만원)
    sitter_monthly = 3000000
    sitter_res = calculate_net_salary(sitter_monthly, is_public_institution=False)
    
    # 시뮬레이션 출력 (1년 근무 기준)
    print("■■■ 1년 근무 및 대출 한도 시뮬레이션 (금리 4.0%, 30년 만기 원리금균등) ■■■\n")
    print_result("선택지 1. 올림픽공원 (한국체육산업개발)", olympic_res, annual_welfare=500000, taxi_cost_monthly=0, years=1)
    print_result("선택지 2. 예술의전당 (월 250만원 기준)", sac_res, annual_welfare=500000, taxi_cost_monthly=150000, years=1)
    print_result("선택지 2-1. 예술의전당 (월 240만원 보수적 기준)", sac_cons_res, annual_welfare=500000, taxi_cost_monthly=150000, years=1)
    print_result("선택지 3. 베이비시터", sitter_res, annual_welfare=0, taxi_cost_monthly=0, years=1)

