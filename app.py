import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime

st.set_page_config(
    page_title="CompEquity - Compensation Benchmarking",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Modern CSS
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    
    * {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    
    .stApp {
        background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
    }
    
    h1, h2, h3 {
        color: #1a1a1a !important;
        font-weight: 700 !important;
        letter-spacing: -0.02em;
    }
    
    .metric-card {
        background: #ffffff;
        border-radius: 12px;
        padding: 24px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.08);
        border: 1px solid #f0f0f0;
        transition: all 0.3s ease;
    }
    
    .metric-card:hover {
        box-shadow: 0 4px 16px rgba(0,0,0,0.12);
        transform: translateY(-2px);
    }
    
    .salary-range-card {
        background: linear-gradient(135deg, #E8F5E9 0%, #C8E6C9 100%);
        border-radius: 12px;
        padding: 24px;
        margin: 16px 0;
        border-left: 4px solid #4CAF50;
    }
    
    .equity-alert {
        background: #FFF3E0;
        border-left: 4px solid #FF9800;
        border-radius: 8px;
        padding: 16px;
        margin: 12px 0;
    }
    
    .stButton button {
        background: linear-gradient(135deg, #4A90E2 0%, #357ABD 100%) !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 10px 24px !important;
        font-weight: 600 !important;
        transition: all 0.3s ease !important;
    }
</style>
""", unsafe_allow_html=True)

# Market data (sample - would be from API in production)
MARKET_DATA = {
    'Software Engineer': {
        'Poland': {'min': 120000, 'median': 180000, 'max': 280000, 'currency': 'PLN'},
        'USA': {'min': 80000, 'median': 130000, 'max': 200000, 'currency': 'USD'},
        'Germany': {'min': 55000, 'median': 75000, 'max': 110000, 'currency': 'EUR'},
        'UK': {'min': 50000, 'median': 70000, 'max': 100000, 'currency': 'GBP'},
        'Netherlands': {'min': 50000, 'median': 70000, 'max': 95000, 'currency': 'EUR'},
    },
    'Product Manager': {
        'Poland': {'min': 140000, 'median': 200000, 'max': 300000, 'currency': 'PLN'},
        'USA': {'min': 90000, 'median': 140000, 'max': 210000, 'currency': 'USD'},
        'Germany': {'min': 60000, 'median': 85000, 'max': 120000, 'currency': 'EUR'},
        'UK': {'min': 55000, 'median': 80000, 'max': 115000, 'currency': 'GBP'},
        'Netherlands': {'min': 55000, 'median': 80000, 'max': 110000, 'currency': 'EUR'},
    },
    'Data Scientist': {
        'Poland': {'min': 130000, 'median': 190000, 'max': 290000, 'currency': 'PLN'},
        'USA': {'min': 85000, 'median': 135000, 'max': 205000, 'currency': 'USD'},
        'Germany': {'min': 58000, 'median': 80000, 'max': 115000, 'currency': 'EUR'},
        'UK': {'min': 52000, 'median': 75000, 'max': 105000, 'currency': 'GBP'},
        'Netherlands': {'min': 52000, 'median': 75000, 'max': 100000, 'currency': 'EUR'},
    },
    'Marketing Manager': {
        'Poland': {'min': 110000, 'median': 160000, 'max': 240000, 'currency': 'PLN'},
        'USA': {'min': 70000, 'median': 110000, 'max': 170000, 'currency': 'USD'},
        'Germany': {'min': 50000, 'median': 70000, 'max': 100000, 'currency': 'EUR'},
        'UK': {'min': 45000, 'median': 65000, 'max': 95000, 'currency': 'GBP'},
        'Netherlands': {'min': 48000, 'median': 68000, 'max': 92000, 'currency': 'EUR'},
    },
    'Sales Director': {
        'Poland': {'min': 150000, 'median': 220000, 'max': 350000, 'currency': 'PLN'},
        'USA': {'min': 95000, 'median': 150000, 'max': 230000, 'currency': 'USD'},
        'Germany': {'min': 65000, 'median': 95000, 'max': 140000, 'currency': 'EUR'},
        'UK': {'min': 60000, 'median': 90000, 'max': 130000, 'currency': 'GBP'},
        'Netherlands': {'min': 62000, 'median': 92000, 'max': 125000, 'currency': 'EUR'},
    }
}

# Cost of living indices (base 100 = average)
COST_OF_LIVING = {
    'Poland': {
        'Warsaw': 65, 'Krakow': 60, 'Wroclaw': 58, 'Poznan': 57, 'Gdansk': 59
    },
    'USA': {
        'San Francisco': 180, 'New York': 170, 'Seattle': 140, 'Austin': 110, 'Remote': 100
    },
    'Germany': {
        'Munich': 115, 'Frankfurt': 110, 'Berlin': 100, 'Hamburg': 105, 'Remote': 95
    },
    'UK': {
        'London': 130, 'Manchester': 95, 'Edinburgh': 100, 'Bristol': 105, 'Remote': 90
    },
    'Netherlands': {
        'Amsterdam': 120, 'Rotterdam': 105, 'Utrecht': 110, 'The Hague': 108, 'Remote': 100
    }
}

# Exchange rates (to EUR for comparison)
EXCHANGE_RATES = {
    'PLN': 0.23,
    'USD': 0.92,
    'EUR': 1.0,
    'GBP': 1.17
}

if 'company_employees' not in st.session_state:
    st.session_state.company_employees = [
        {
            'name': 'Jan Kowalski',
            'role': 'Software Engineer',
            'location': 'Poland',
            'city': 'Warsaw',
            'salary': 160000,
            'currency': 'PLN',
            'gender': 'Male',
            'years_experience': 5,
            'department': 'Engineering'
        },
        {
            'name': 'Anna Nowak',
            'role': 'Software Engineer',
            'location': 'Poland',
            'city': 'Krakow',
            'salary': 145000,
            'currency': 'PLN',
            'gender': 'Female',
            'years_experience': 5,
            'department': 'Engineering'
        },
        {
            'name': 'John Smith',
            'role': 'Product Manager',
            'location': 'USA',
            'city': 'San Francisco',
            'salary': 155000,
            'currency': 'USD',
            'gender': 'Male',
            'years_experience': 7,
            'department': 'Product'
        },
        {
            'name': 'Maria Garcia',
            'role': 'Product Manager',
            'location': 'USA',
            'city': 'Austin',
            'salary': 135000,
            'currency': 'USD',
            'gender': 'Female',
            'years_experience': 7,
            'department': 'Product'
        }
    ]

def convert_to_eur(amount, currency):
    """Convert any currency to EUR for comparison"""
    return amount * EXCHANGE_RATES[currency]

def calculate_adjusted_salary(salary, currency, city, target_city, target_country):
    """Calculate cost of living adjusted salary"""
    # Find original and target COL indices
    original_col = None
    target_col = None
    
    for country, cities in COST_OF_LIVING.items():
        if city in cities:
            original_col = cities[city]
        if target_city in cities and country == target_country:
            target_col = cities[target_city]
    
    if original_col and target_col:
        adjusted = salary * (target_col / original_col)
        return adjusted
    return salary

def analyze_pay_equity(employees):
    """Analyze pay equity across demographics"""
    df = pd.DataFrame(employees)
    
    issues = []
    
    # Gender pay gap by role
    for role in df['role'].unique():
        role_data = df[df['role'] == role].copy()
        if len(role_data) > 1 and len(role_data['gender'].unique()) > 1:
            # Convert all to EUR
            role_data['salary_eur'] = role_data.apply(
                lambda x: convert_to_eur(x['salary'], x['currency']), axis=1
            )
            
            male_avg = role_data[role_data['gender'] == 'Male']['salary_eur'].mean()
            female_avg = role_data[role_data['gender'] == 'Female']['salary_eur'].mean()
            
            if male_avg > 0 and female_avg > 0:
                gap_pct = ((male_avg - female_avg) / male_avg) * 100
                if abs(gap_pct) > 5:  # More than 5% difference
                    issues.append({
                        'type': 'Gender Pay Gap',
                        'role': role,
                        'gap': gap_pct,
                        'severity': 'High' if abs(gap_pct) > 15 else 'Medium'
                    })
    
    return issues

def main():
    # Header
    st.markdown("""
    <div style='text-align: center; padding: 40px 0 20px 0;'>
        <h1 style='background: linear-gradient(135deg, #4CAF50 0%, #45a049 100%); 
                   -webkit-background-clip: text; -webkit-text-fill-color: transparent;
                   font-size: 3rem;'>
            CompEquity
        </h1>
        <p style='font-size: 18px; color: #6c757d; font-weight: 500;'>
            Global Compensation Benchmarking & Pay Equity Analysis
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.markdown("### Quick Actions")
        if st.button("Add Employee", use_container_width=True):
            st.session_state.show_add_form = True
        
        st.markdown("---")
        st.markdown("### Company Overview")
        
        total_employees = len(st.session_state.company_employees)
        st.metric("Total Employees", total_employees)
        
        # Calculate average salary in EUR
        avg_salary_eur = sum([convert_to_eur(e['salary'], e['currency']) 
                              for e in st.session_state.company_employees]) / total_employees
        st.metric("Avg Salary", f"€{avg_salary_eur:,.0f}")
        
        st.markdown("---")
        st.markdown("### Supported Markets")
        st.write("🇵🇱 Poland")
        st.write("🇺🇸 United States")
        st.write("🇩🇪 Germany")
        st.write("🇬🇧 United Kingdom")
        st.write("🇳🇱 Netherlands")
    
    # Main tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "Market Benchmarking", "Pay Equity Analysis", "Offer Simulator", "Salary Bands", "Cost of Living"
    ])
    
    with tab1:
        st.markdown("### Market Rate Benchmarking")
        
        col1, col2 = st.columns(2)
        
        with col1:
            role = st.selectbox("Select Role", list(MARKET_DATA.keys()))
        
        with col2:
            country = st.selectbox("Select Market", list(MARKET_DATA[role].keys()))
        
        market_data = MARKET_DATA[role][country]
        
        # Display market data
        st.markdown(f"""
        <div class='salary-range-card'>
            <h3 style='margin: 0 0 16px 0; color: #2E7D32;'>{role} - {country}</h3>
            <div style='display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 20px;'>
                <div>
                    <div style='color: #6c757d; font-size: 13px; font-weight: 600;'>MINIMUM</div>
                    <div style='font-size: 28px; font-weight: 700; color: #1a1a1a;'>
                        {market_data['min']:,} {market_data['currency']}
                    </div>
                    <div style='color: #6c757d; font-size: 12px;'>
                        ≈ €{convert_to_eur(market_data['min'], market_data['currency']):,.0f}
                    </div>
                </div>
                <div>
                    <div style='color: #6c757d; font-size: 13px; font-weight: 600;'>MEDIAN</div>
                    <div style='font-size: 28px; font-weight: 700; color: #4CAF50;'>
                        {market_data['median']:,} {market_data['currency']}
                    </div>
                    <div style='color: #6c757d; font-size: 12px;'>
                        ≈ €{convert_to_eur(market_data['median'], market_data['currency']):,.0f}
                    </div>
                </div>
                <div>
                    <div style='color: #6c757d; font-size: 13px; font-weight: 600;'>MAXIMUM</div>
                    <div style='font-size: 28px; font-weight: 700; color: #1a1a1a;'>
                        {market_data['max']:,} {market_data['currency']}
                    </div>
                    <div style='color: #6c757d; font-size: 12px;'>
                        ≈ €{convert_to_eur(market_data['max'], market_data['currency']):,.0f}
                    </div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Salary distribution visualization
        st.markdown("### Salary Distribution")
        
        fig = go.Figure()
        
        fig.add_trace(go.Box(
            y=[market_data['min'], market_data['median'], market_data['max']],
            name=country,
            marker_color='#4CAF50',
            boxmean='sd'
        ))
        
        fig.update_layout(
            height=400,
            yaxis_title=f"Salary ({market_data['currency']})",
            showlegend=False,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='#ffffff',
            font=dict(family='Inter', color='#1a1a1a')
        )
        
        st.plotly_chart(fig, use_container_width=True, key="market_box_plot")
        
        # Multi-market comparison
        st.markdown("### Multi-Market Comparison")
        
        comparison_data = []
        for market, data in MARKET_DATA[role].items():
            comparison_data.append({
                'Market': market,
                'Median (EUR)': convert_to_eur(data['median'], data['currency']),
                'Min (EUR)': convert_to_eur(data['min'], data['currency']),
                'Max (EUR)': convert_to_eur(data['max'], data['currency'])
            })
        
        df_comparison = pd.DataFrame(comparison_data).sort_values('Median (EUR)', ascending=False)
        
        fig = go.Figure()
        
        fig.add_trace(go.Bar(
            x=df_comparison['Market'],
            y=df_comparison['Median (EUR)'],
            name='Median',
            marker_color='#4CAF50',
            text=df_comparison['Median (EUR)'].apply(lambda x: f"€{x:,.0f}"),
            textposition='outside'
        ))
        
        fig.update_layout(
            height=400,
            yaxis_title="Annual Salary (EUR)",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='#ffffff',
            font=dict(family='Inter', color='#1a1a1a')
        )
        
        st.plotly_chart(fig, use_container_width=True, key="market_comparison")
    
    with tab2:
        st.markdown("### Pay Equity Analysis")
        
        equity_issues = analyze_pay_equity(st.session_state.company_employees)
        
        if not equity_issues:
            st.success("No significant pay equity issues detected!")
        else:
            st.warning(f"Found {len(equity_issues)} potential pay equity issues")
            
            for issue in equity_issues:
                severity_color = '#dc3545' if issue['severity'] == 'High' else '#ff9800'
                st.markdown(f"""
                <div class='equity-alert' style='border-left-color: {severity_color};'>
                    <div style='font-weight: 600; font-size: 16px; color: #1a1a1a; margin-bottom: 8px;'>
                        {issue['type']} - {issue['role']}
                        <span style='background: {severity_color}20; color: {severity_color}; 
                              padding: 4px 12px; border-radius: 12px; font-size: 12px; margin-left: 8px;'>
                            {issue['severity']} SEVERITY
                        </span>
                    </div>
                    <p style='margin: 0; color: #6c757d;'>
                        Pay gap: {abs(issue['gap']):.1f}% {'(Males paid more)' if issue['gap'] > 0 else '(Females paid more)'}
                    </p>
                </div>
                """, unsafe_allow_html=True)
        
        # Gender pay comparison by role
        st.markdown("### Gender Pay Comparison")
        
        df = pd.DataFrame(st.session_state.company_employees)
        df['salary_eur'] = df.apply(lambda x: convert_to_eur(x['salary'], x['currency']), axis=1)
        
        gender_role_data = []
        for role in df['role'].unique():
            role_data = df[df['role'] == role]
            for gender in role_data['gender'].unique():
                avg_salary = role_data[role_data['gender'] == gender]['salary_eur'].mean()
                gender_role_data.append({
                    'Role': role,
                    'Gender': gender,
                    'Average Salary (EUR)': avg_salary
                })
        
        df_gender = pd.DataFrame(gender_role_data)
        
        fig = px.bar(
            df_gender,
            x='Role',
            y='Average Salary (EUR)',
            color='Gender',
            barmode='group',
            color_discrete_map={'Male': '#4A90E2', 'Female': '#E91E63'}
        )
        
        fig.update_layout(
            height=400,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='#ffffff',
            font=dict(family='Inter', color='#1a1a1a')
        )
        
        st.plotly_chart(fig, use_container_width=True, key="gender_comparison")
        
        # Detailed employee list
        st.markdown("### Employee Compensation Details")
        
        display_df = df[['name', 'role', 'location', 'gender', 'salary', 'currency', 'salary_eur']].copy()
        display_df['salary_eur'] = display_df['salary_eur'].apply(lambda x: f"€{x:,.0f}")
        display_df.columns = ['Name', 'Role', 'Location', 'Gender', 'Salary', 'Currency', 'Salary (EUR)']
        
        st.dataframe(display_df, use_container_width=True, hide_index=True)
    
    with tab3:
        st.markdown("### Offer Negotiation Simulator")
        
        col1, col2 = st.columns(2)
        
        with col1:
            offer_role = st.selectbox("Role", list(MARKET_DATA.keys()), key="offer_role")
            offer_country = st.selectbox("Country", list(MARKET_DATA[offer_role].keys()), key="offer_country")
            offer_city = st.selectbox("City", list(COST_OF_LIVING[offer_country].keys()), key="offer_city")
        
        with col2:
            years_exp = st.slider("Years of Experience", 0, 20, 5)
            performance = st.select_slider("Performance Level", 
                                         options=['Below Average', 'Average', 'Above Average', 'Exceptional'],
                                         value='Average')
            competing_offer = st.checkbox("Has competing offer?")
        
        # Calculate recommended offer
        market_data = MARKET_DATA[offer_role][offer_country]
        base_offer = market_data['median']
        
        # Adjustments
        if years_exp < 3:
            base_offer = market_data['min'] + (market_data['median'] - market_data['min']) * 0.5
        elif years_exp > 10:
            base_offer = market_data['median'] + (market_data['max'] - market_data['median']) * 0.5
        
        if performance == 'Below Average':
            base_offer *= 0.9
        elif performance == 'Above Average':
            base_offer *= 1.1
        elif performance == 'Exceptional':
            base_offer *= 1.2
        
        if competing_offer:
            base_offer *= 1.08
        
        base_offer = int(base_offer)
        
        st.markdown(f"""
        <div class='salary-range-card'>
            <h3 style='margin: 0 0 16px 0; color: #2E7D32;'>Recommended Offer</h3>
            <div style='font-size: 42px; font-weight: 700; color: #4CAF50; margin-bottom: 8px;'>
                {base_offer:,} {market_data['currency']}
            </div>
            <div style='color: #6c757d; font-size: 16px;'>
                ≈ €{convert_to_eur(base_offer, market_data['currency']):,.0f} EUR
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Negotiation range
        col1, col2, col3 = st.columns(3)
        
        with col1:
            conservative = int(base_offer * 0.95)
            st.metric("Conservative", f"{conservative:,} {market_data['currency']}")
        
        with col2:
            target = base_offer
            st.metric("Target", f"{target:,} {market_data['currency']}")
        
        with col3:
            stretch = int(base_offer * 1.1)
            st.metric("Stretch", f"{stretch:,} {market_data['currency']}")
        
        # Comparison to market
        percentile = ((base_offer - market_data['min']) / (market_data['max'] - market_data['min'])) * 100
        
        st.markdown("### Market Positioning")
        st.progress(percentile / 100)
        st.write(f"This offer is at the **{percentile:.0f}th percentile** for {offer_role} in {offer_country}")
    
    with tab4:
        st.markdown("### Salary Band Recommendations")
        
        selected_role = st.selectbox("Select Role for Band Analysis", list(MARKET_DATA.keys()), key="band_role")
        selected_country = st.selectbox("Select Market", list(MARKET_DATA[selected_role].keys()), key="band_country")
        
        market_data = MARKET_DATA[selected_role][selected_country]
        
        # Generate salary bands (Junior, Mid, Senior, Lead)
        salary_range = market_data['max'] - market_data['min']
        
        bands = {
            'Junior': {
                'min': market_data['min'],
                'mid': int(market_data['min'] + salary_range * 0.2),
                'max': int(market_data['min'] + salary_range * 0.3)
            },
            'Mid-Level': {
                'min': int(market_data['min'] + salary_range * 0.3),
                'mid': int(market_data['min'] + salary_range * 0.5),
                'max': int(market_data['min'] + salary_range * 0.65)
            },
            'Senior': {
                'min': int(market_data['min'] + salary_range * 0.65),
                'mid': int(market_data['min'] + salary_range * 0.8),
                'max': int(market_data['min'] + salary_range * 0.9)
            },
            'Lead/Principal': {
                'min': int(market_data['min'] + salary_range * 0.9),
                'mid': int(market_data['min'] + salary_range * 0.95),
                'max': market_data['max']
            }
        }
        
        for level, band in bands.items():
            st.markdown(f"""
            <div class='metric-card' style='margin: 16px 0;'>
                <h4 style='margin: 0 0 12px 0; color: #1a1a1a;'>{level}</h4>
                <div style='display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 16px;'>
                    <div>
                        <div style='color: #6c757d; font-size: 12px;'>MINIMUM</div>
                        <div style='font-size: 20px; font-weight: 600;'>{band['min']:,}</div>
                    </div>
                    <div>
                        <div style='color: #6c757d; font-size: 12px;'>MIDPOINT</div>
                        <div style='font-size: 20px; font-weight: 600; color: #4CAF50;'>{band['mid']:,}</div>
                    </div>
                    <div>
                        <div style='color: #6c757d; font-size: 12px;'>MAXIMUM</div>
                        <div style='font-size: 20px; font-weight: 600;'>{band['max']:,}</div>
                    </div>
                </div>
                <div style='margin-top: 8px; color: #6c757d; font-size: 12px;'>
                    Currency: {market_data['currency']} | 
                    EUR Range: €{convert_to_eur(band['min'], market_data['currency']):,.0f} - 
                    €{convert_to_eur(band['max'], market_data['currency']):,.0f}
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        # Visualization
        fig = go.Figure()
        
        for level, band in bands.items():
            fig.add_trace(go.Box(
                x=[level] * 3,
                y=[band['min'], band['mid'], band['max']],
                name=level,
                boxmean=True
            ))
        
        fig.update_layout(
            title=f"Salary Bands for {selected_role} in {selected_country}",
            yaxis_title=f"Salary ({market_data['currency']})",
            height=400,
            showlegend=False,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='#ffffff',
            font=dict(family='Inter', color='#1a1a1a')
        )
        
        st.plotly_chart(fig, use_container_width=True, key="salary_bands")
    
    with tab5:
        st.markdown("### Cost of Living Adjustments")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### Original Location")
            original_country = st.selectbox("Country", list(COST_OF_LIVING.keys()), key="orig_country")
            original_city = st.selectbox("City", list(COST_OF_LIVING[original_country].keys()), key="orig_city")
            original_salary = st.number_input("Current Salary", min_value=0, value=100000, step=5000)
            original_currency = st.selectbox("Currency", ['PLN', 'USD', 'EUR', 'GBP'], key="orig_currency")
        
        with col2:
            st.markdown("#### Target Location")
            target_country = st.selectbox("Country", list(COST_OF_LIVING.keys()), key="target_country")
            target_city = st.selectbox("City", list(COST_OF_LIVING[target_country].keys()), key="target_city")
        
        # Calculate adjusted salary
        original_col = COST_OF_LIVING[original_country][original_city]
        target_col = COST_OF_LIVING[target_country][target_city]
        
        adjusted_salary = original_salary * (target_col / original_col)
        
        # Convert to target currency (simplified - would need actual currency conversion)
        target_currency = {
            'Poland': 'PLN',
            'USA': 'USD',
            'Germany': 'EUR',
            'UK': 'GBP',
            'Netherlands': 'EUR'
        }[target_country]
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Results
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown(f"""
            <div class='metric-card' style='text-align: center;'>
                <div style='color: #6c757d; font-size: 13px; font-weight: 600; margin-bottom: 8px;'>
                    ORIGINAL SALARY
                </div>
                <div style='font-size: 32px; font-weight: 700; color: #1a1a1a;'>
                    {original_salary:,}
                </div>
                <div style='color: #6c757d; font-size: 14px;'>
                    {original_currency} in {original_city}
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            adjustment_pct = ((target_col - original_col) / original_col) * 100
            st.markdown(f"""
            <div class='metric-card' style='text-align: center;'>
                <div style='color: #6c757d; font-size: 13px; font-weight: 600; margin-bottom: 8px;'>
                    ADJUSTMENT
                </div>
                <div style='font-size: 32px; font-weight: 700; color: {"#4CAF50" if adjustment_pct > 0 else "#dc3545"};'>
                    {adjustment_pct:+.1f}%
                </div>
                <div style='color: #6c757d; font-size: 14px;'>
                    COL Difference
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown(f"""
            <div class='metric-card' style='text-align: center;'>
                <div style='color: #6c757d; font-size: 13px; font-weight: 600; margin-bottom: 8px;'>
                    ADJUSTED SALARY
                </div>
                <div style='font-size: 32px; font-weight: 700; color: #4CAF50;'>
                    {adjusted_salary:,.0f}
                </div>
                <div style='color: #6c757d; font-size: 14px;'>
                    {target_currency} in {target_city}
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Explanation
        if adjustment_pct > 0:
            st.info(f"💡 **Insight:** {target_city} has a {abs(adjustment_pct):.1f}% higher cost of living than {original_city}. "
                   f"To maintain the same purchasing power, the salary should be increased to {adjusted_salary:,.0f} {target_currency}.")
        elif adjustment_pct < 0:
            st.info(f"💡 **Insight:** {target_city} has a {abs(adjustment_pct):.1f}% lower cost of living than {original_city}. "
                   f"An equivalent salary would be {adjusted_salary:,.0f} {target_currency} to maintain the same lifestyle.")
        else:
            st.info(f"💡 **Insight:** {target_city} and {original_city} have similar costs of living.")
        
        # City comparison chart
        st.markdown("### Cost of Living Index Comparison")
        
        all_cities_data = []
        for country, cities in COST_OF_LIVING.items():
            for city, index in cities.items():
                all_cities_data.append({
                    'City': f"{city}, {country}",
                    'COL Index': index,
                    'Country': country
                })
        
        df_col = pd.DataFrame(all_cities_data).sort_values('COL Index', ascending=False)
        
        fig = px.bar(
            df_col,
            x='City',
            y='COL Index',
            color='Country',
            title='Cost of Living Index by City (Base 100 = Average)'
        )
        
        fig.update_layout(
            height=500,
            xaxis_tickangle=-45,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='#ffffff',
            font=dict(family='Inter', color='#1a1a1a')
        )
        
        st.plotly_chart(fig, use_container_width=True, key="col_comparison")
    
    # Footer
    st.markdown("<br><br>", unsafe_allow_html=True)
    st.markdown("""
    <div style='text-align: center; padding: 30px 20px; background: #ffffff; 
                border-radius: 12px; margin-top: 40px; box-shadow: 0 2px 8px rgba(0,0,0,0.08);'>
        <div style='font-size: 18px; font-weight: 700; color: #1a1a1a; margin-bottom: 8px;'>
            CompEquity
        </div>
        <div style='color: #6c757d; font-size: 14px; margin-bottom: 16px;'>
            Make data-driven compensation decisions across global markets
        </div>
        <div style='color: #9e9e9e; font-size: 12px;'>
            © 2025 CompEquity • Market data updated monthly • Privacy Policy • Terms
        </div>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()