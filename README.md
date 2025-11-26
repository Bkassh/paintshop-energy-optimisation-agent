# Paintshop Energy Optimization Agent

Intelligent conversational agent for optimizing energy consumption in car manufacturing paint shops using AWS Bedrock Strand Agents.

## Architecture

- **Data Layer**: AWS IoT SiteWise for real-time asset data
- **Knowledge Base**: AWS Bedrock Knowledge Base with SOPs and manuals  
- **Agent**: Bedrock Strand Agent with specialized tools
- **UI**: Streamlit chat interface

## Key Capabilities

| Query Type | Example | Tool Used |
|------------|---------|-----------|
| Real-time Data | "What is the current temperature of Oven A?" | `get_sitewise_property` |
| Energy Analysis | "Chart CO2 emission for Booth 3 over 24 hours" | `get_co2_timeseries` |
| SOP Guidance | "What is the optimal drying cycle for Model X?" | `get_knowledge_base_answer` |

## Deployment Steps

### Prerequisites
```bash
pip install agentcore-cli
aws configure
```

### 1. Configure Agent
```bash
agentcore configure agentcore_config.yaml
```

### 2. Deploy to AWS
```bash
agentcore launch agentcore_config.yaml
```

### 3. Run Streamlit UI
```bash
# Update AGENT_ENDPOINT_URL in streamlit_ui.py with deployed endpoint
streamlit run streamlit_ui.py
```

## Files

- `agent_definition.py` - Strand Agent implementation with tools
- `agentcore_config.yaml` - Deployment configuration
- `streamlit_ui.py` - Chat interface
- `requirements.txt` - Python dependencies

## Agent Tools

### SiteWiseDataTool
Retrieves current property values from paint shop assets (temperature, pressure, CO2).

### CO2TimeseriesAnalyzer  
Analyzes historical CO2 emission data for energy optimization insights.

### KBRetrieverTool
Accesses SOPs and energy optimization guidelines from Bedrock Knowledge Base.

## Local Testing

```bash
python agent_definition.py
```

## Production Deployment

The agent is deployed as a serverless Bedrock Agent with:
- Lambda function for tool execution
- API Gateway for Streamlit integration
- IAM roles with SiteWise and Bedrock permissions