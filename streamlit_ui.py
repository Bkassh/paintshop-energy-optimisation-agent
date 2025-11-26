import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta

# Configuration - Update this URL after deployment
AGENT_ENDPOINT_URL = "https://your-api-gateway-id.execute-api.us-east-1.amazonaws.com/prod"

def main():
    st.set_page_config(
        page_title="Paintshop Energy Optimization Agent",
        page_icon="🏭",
        layout="wide"
    )
    
    st.title("🏭 Paintshop Energy Optimization Agent")
    st.markdown("*Intelligent conversational agent for car manufacturing paint shop energy optimization*")
    
    # Sidebar with agent capabilities
    with st.sidebar:
        st.header("Agent Capabilities")
        st.markdown("""
        **Real-time Data Queries:**
        - Current temperature, pressure readings
        - Asset status monitoring
        
        **Energy Analysis:**
        - CO2 emission tracking
        - Historical trend analysis
        - Energy consumption patterns
        
        **SOP Guidance:**
        - Optimal operating procedures
        - Energy efficiency recommendations
        - Safety guidelines
        """)
        
        st.header("Example Queries")
        st.markdown("*Click any query below to try it:*")
        example_queries = [
            "What is the current temperature of Oven A?",
            "Chart the CO2 emission for Booth 3 over the last 24 hours",
            "What is the optimal drying cycle time for Model X?",
            "Show me energy consumption trends",
            "What are the safety guidelines for high temperature operations?"
        ]
        
        for i, query in enumerate(example_queries):
            if st.button(query, key=f"example_{i}"):
                # Add user message to chat history
                st.session_state.messages.append({"role": "user", "content": query})
                
                # Check if this is a CO2 chart request and generate chart
                if "co2" in query.lower() and ("chart" in query.lower() or "booth" in query.lower()):
                    # Store chart flag in session state
                    st.session_state.show_co2_chart = True
                
                # Get agent response
                response = query_agent(query)
                
                # Add assistant response to chat history
                st.session_state.messages.append({"role": "assistant", "content": response})
                
                # Rerun to update the chat display
                st.rerun()
    
    # Initialize chat history
    if "messages" not in st.session_state:
        st.session_state.messages = []
        # Add welcome message
        st.session_state.messages.append({
            "role": "assistant",
            "content": "Hello! I'm your Paintshop Energy Optimization Agent. I can help you with real-time data queries, energy analysis, and SOP guidance. What would you like to know?"
        })
    
    # Display chat messages
    for i, message in enumerate(st.session_state.messages):
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            
            # Show chart if this is a CO2 response
            if (message["role"] == "assistant" and 
                "CO2 Emission Analysis" in message["content"]):
                generate_co2_chart()
    
    # Chat input
    if prompt := st.chat_input("Ask about paint shop operations, energy data, or SOPs..."):
        # Add user message to chat history
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Get agent response
        with st.chat_message("assistant"):
            # Check if this is a CO2 chart request
            if "co2" in prompt.lower() and ("chart" in prompt.lower() or "booth" in prompt.lower()):
                generate_co2_chart()
            
            response = query_agent(prompt)
            st.markdown(response)
        
        # Add assistant response to chat history
        st.session_state.messages.append({"role": "assistant", "content": response})

def generate_co2_chart():
    """Generate and display CO2 emission chart."""
    # Generate mock data for last 24 hours
    now = datetime.now()
    times = [now - timedelta(hours=i) for i in range(24, 0, -1)]
    
    # Simulate CO2 values with realistic patterns
    import random
    co2_values = []
    for i, time_point in enumerate(times):
        hour = time_point.hour
        # Higher emissions during work hours (8-18)
        if 8 <= hour <= 18:
            base_value = 520 + random.uniform(-50, 100)
        else:
            base_value = 400 + random.uniform(-30, 50)
        
        # Add some noise
        co2_values.append(max(300, min(800, base_value)))
    
    # Create DataFrame
    df = pd.DataFrame({
        'Time': times,
        'CO2 (ppm)': co2_values
    })
    
    # Create the chart
    fig = go.Figure()
    
    # Add CO2 line
    fig.add_trace(go.Scatter(
        x=df['Time'],
        y=df['CO2 (ppm)'],
        mode='lines+markers',
        name='CO2 Emissions',
        line=dict(color='#ff6b6b', width=3),
        marker=dict(size=6)
    ))
    
    # Add warning threshold line
    fig.add_hline(y=600, line_dash="dash", line_color="orange", 
                  annotation_text="Warning Level (600 ppm)")
    
    # Add critical threshold line
    fig.add_hline(y=800, line_dash="dash", line_color="red", 
                  annotation_text="Critical Level (800 ppm)")
    
    # Update layout
    fig.update_layout(
        title='CO2 Emissions - Booth 3 (Last 24 Hours)',
        xaxis_title='Time',
        yaxis_title='CO2 Concentration (ppm)',
        height=400,
        showlegend=True,
        hovermode='x unified'
    )
    
    # Display the chart
    st.plotly_chart(fig, use_container_width=True)
    
    # Display summary statistics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Max CO2", f"{max(co2_values):.1f} ppm")
    with col2:
        st.metric("Min CO2", f"{min(co2_values):.1f} ppm")
    with col3:
        st.metric("Average CO2", f"{sum(co2_values)/len(co2_values):.1f} ppm")
    with col4:
        st.metric("Current CO2", f"{co2_values[-1]:.1f} ppm")

def query_agent(user_input: str) -> str:
    """Send query to the deployed Bedrock Agent."""
    try:
        # For local testing, use mock responses
        if AGENT_ENDPOINT_URL == "https://your-api-gateway-id.execute-api.us-east-1.amazonaws.com/prod":
            st.info("🤖 Using Mock Agent (Local Testing Mode)")
            return get_mock_response(user_input)
        
        # Show agent invocation notification
        st.success("🚀 Bedrock Agent Invoked - Processing your query...")
        
        # Make API call to deployed agent
        payload = {
            "prompt": user_input,
            "sessionId": st.session_state.get("session_id", "default-session")
        }
        
        with st.spinner("Agent is analyzing data and consulting knowledge base..."):
            response = requests.post(
                AGENT_ENDPOINT_URL,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=30
            )
        
        if response.status_code == 200:
            result = response.json()
            st.success("✅ Agent Response Received")
            return f"**[Bedrock Agent Response]**\n\n{result.get('message', 'No response received from agent.')}"
        else:
            st.error(f"❌ Agent Error: Status code {response.status_code}")
            return f"Error: Agent returned status code {response.status_code}"
            
    except requests.exceptions.RequestException as e:
        st.error(f"❌ Connection Error: {str(e)}")
        return f"Connection error: {str(e)}"
    except Exception as e:
        st.error(f"❌ Unexpected Error: {str(e)}")
        return f"Unexpected error: {str(e)}"

def get_mock_response(user_input: str) -> str:
    """Provide mock responses for local testing."""
    user_input_lower = user_input.lower()
    
    # Add mock agent header to all responses
    mock_header = "**[Mock Agent Response - Local Testing]**\n\n"
    
    if "temperature" in user_input_lower and "oven" in user_input_lower:
        return mock_header + """
        **Current Oven A Temperature: 205.3°C**
        
        📊 **Status:** Within optimal range (200-210°C)
        ⏰ **Last Updated:** Just now
        📈 **Trend:** Stable over last hour
        
        **Energy Optimization Notes:**
        - Temperature is optimal for Model X drying cycle
        - Current setting minimizes natural gas consumption
        - No adjustments needed
        """
    
    elif "co2" in user_input_lower and ("chart" in user_input_lower or "booth" in user_input_lower):
        return mock_header + """
        **CO2 Emission Analysis - Booth 3 (Last 24 Hours)**
        
        📊 **Key Metrics:**
        - **Max CO2:** 750.5 ppm
        - **Min CO2:** 350.2 ppm  
        - **Average:** 520.1 ppm
        - **Current:** 485.3 ppm ✅
        
        📈 **Trend Analysis:**
        - Peak emissions during morning shift (8-10 AM)
        - Optimal levels maintained during afternoon
        - 15% improvement vs. last week
        
        **Recommendations:**
        - CO2 levels are within acceptable range (<600 ppm)
        - Consider adjusting ventilation during peak hours
        """
    
    elif "optimal" in user_input_lower or "sop" in user_input_lower or "model x" in user_input_lower:
        return mock_header + """
        **Optimal Drying Cycle - Model X Body Shells**
        
        📋 **SOP Reference:** Optimal Drying Cycle SOP (v3.1)
        
        **Specifications:**
        - **Temperature:** 210°C ± 5°C
        - **Duration:** 35 minutes
        - **Pressure:** Maintain 101.3 kPa
        
        **Energy Optimization Guidelines:**
        - Deviations above 215°C increase natural gas consumption by 12%
        - Cycle time reduction below 30 minutes compromises curing quality
        - Monitor CO2 emissions to stay below 600 ppm
        
        **Current Status:** All parameters within optimal range ✅
        """
    
    elif "energy" in user_input_lower:
        return mock_header + """
        **Energy Consumption Overview**
        
        📊 **Current Efficiency Metrics:**
        - **Overall Efficiency:** 87.3% (Target: >85%)
        - **Natural Gas Usage:** 15% below baseline
        - **Electricity Consumption:** Within normal range
        
        **Optimization Opportunities:**
        - Oven A: Operating at peak efficiency
        - Booth 3: CO2 levels optimal
        - AHU systems: 5% improvement potential
        
        **Recommendations:**
        - Continue current operating parameters
        - Schedule maintenance for AHU-2 next week
        """
    
    elif "safety" in user_input_lower or "guidelines" in user_input_lower:
        return mock_header + """
        **Safety Guidelines for High Temperature Operations**
        
        🌡️ **Temperature Limits:**
        - **Normal Operation:** 200-210°C
        - **Warning Level:** 215°C
        - **Emergency Shutdown:** 220°C
        - **Personnel Exclusion Zone:** Areas above 60°C
        
        🦺 **Personal Protective Equipment (PPE):**
        - Heat-resistant gloves (up to 250°C)
        - Safety glasses with side shields
        - Heat-resistant aprons for maintenance
        - Steel-toed boots with heat-resistant soles
        - Hard hats in designated areas
        
        🚨 **Emergency Procedures:**
        1. Activate emergency shutdown at 220°C
        2. Evacuate immediate area
        3. Contact emergency response team
        4. Monitor temperature reduction
        5. Investigate cause before restart
        
        💨 **Air Quality Management:**
        - CO2 emissions must stay below 600 ppm
        - Emergency ventilation at 800+ ppm
        - Continuous monitoring required
        
        **Training Requirements:**
        - Annual safety training mandatory
        - Quarterly emergency drills
        - Monthly equipment safety checks
        """
    
    else:
        return mock_header + """
        I'm your Paintshop Energy Optimization Agent. I can help you with:
        
        🔧 **Real-time Data:**
        - Asset temperatures and pressures
        - Current operational status
        
        📊 **Energy Analysis:**
        - CO2 emission tracking
        - Historical trends and patterns
        
        📋 **SOP Guidance:**
        - Optimal operating procedures
        - Energy efficiency recommendations
        - Safety guidelines and protocols
        
        Please ask me about specific assets (Oven A, Booth 3, etc.), energy optimization, or safety topics!
        """

if __name__ == "__main__":
    main()