import streamlit as st
import requests
import json
import time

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
        example_queries = [
            "What is the current temperature of Oven A?",
            "Chart the CO2 emission for Booth 3 over the last 24 hours",
            "What is the optimal drying cycle time for Model X?",
            "Show me energy consumption trends",
            "What are the safety guidelines for high temperature operations?"
        ]
        
        for query in example_queries:
            if st.button(query, key=f"example_{hash(query)}"):
                st.session_state.user_input = query
    
    # Initialize chat history
    if "messages" not in st.session_state:
        st.session_state.messages = []
        # Add welcome message
        st.session_state.messages.append({
            "role": "assistant",
            "content": "Hello! I'm your Paintshop Energy Optimization Agent. I can help you with real-time data queries, energy analysis, and SOP guidance. What would you like to know?"
        })
    
    # Display chat messages
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    # Chat input
    if prompt := st.chat_input("Ask about paint shop operations, energy data, or SOPs..."):
        # Add user message to chat history
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Get agent response
        with st.chat_message("assistant"):
            with st.spinner("Analyzing your query..."):
                response = query_agent(prompt)
                st.markdown(response)
        
        # Add assistant response to chat history
        st.session_state.messages.append({"role": "assistant", "content": response})

def query_agent(user_input: str) -> str:
    """Send query to the deployed Bedrock Agent."""
    try:
        # For local testing, use mock responses
        if AGENT_ENDPOINT_URL == "https://your-api-gateway-id.execute-api.us-east-1.amazonaws.com/prod":
            return get_mock_response(user_input)
        
        # Make API call to deployed agent
        payload = {
            "prompt": user_input,
            "sessionId": st.session_state.get("session_id", "default-session")
        }
        
        response = requests.post(
            AGENT_ENDPOINT_URL,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            return result.get("message", "No response received from agent.")
        else:
            return f"Error: Agent returned status code {response.status_code}"
            
    except requests.exceptions.RequestException as e:
        return f"Connection error: {str(e)}"
    except Exception as e:
        return f"Unexpected error: {str(e)}"

def get_mock_response(user_input: str) -> str:
    """Provide mock responses for local testing."""
    user_input_lower = user_input.lower()
    
    if "temperature" in user_input_lower and "oven" in user_input_lower:
        return """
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
        return """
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
        return """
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
        return """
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
    
    else:
        return """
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
        
        Please ask me about specific assets (Oven A, Booth 3, etc.) or energy optimization topics!
        """

if __name__ == "__main__":
    main()