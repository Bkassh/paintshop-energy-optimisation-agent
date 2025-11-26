# Paintshop Energy Optimization Agent - Strand Agent Implementation
# Deployed via 'agentcore configure/launch'

from typing import Dict, Any, List
import boto3
import time
import json
from strands import Agent, tool

# AWS clients for real data access
sitewise = boto3.client('iotsitewise')
bedrock_runtime = boto3.client('bedrock-runtime')

# --- STRAND AGENT TOOLS ---

@tool
def get_sitewise_property(asset_id: str, property_name: str) -> Dict[str, Any]:
    """
    SiteWiseDataTool: Retrieves current property values from paint shop assets.
    Answers queries like: "What is the current temperature of Oven A?"
    """
    try:
        # Map asset names to actual SiteWise asset IDs
        asset_map = {
            "Oven_A": "asset-oven-a-123",
            "Booth_3": "asset-booth-3-456",
            "AHU_1": "asset-ahu-1-789"
        }
        
        property_map = {
            "Temperature": "temp-property-id",
            "Pressure": "pressure-property-id",
            "CO2_Emission": "co2-property-id"
        }
        
        sitewise_asset_id = asset_map.get(asset_id)
        sitewise_property_id = property_map.get(property_name)
        
        if not sitewise_asset_id or not sitewise_property_id:
            # Fallback to mock data for demo
            return {
                "status": "success",
                "asset_id": asset_id,
                "property_name": property_name,
                "value": round(200 + (time.time() % 10), 2),
                "unit": "°C" if property_name == "Temperature" else "kPa",
                "source": "Mock Data"
            }
        
        response = sitewise.get_asset_property_value(
            assetId=sitewise_asset_id,
            propertyId=sitewise_property_id
        )
        
        return {
            "status": "success",
            "asset_id": asset_id,
            "property_name": property_name,
            "value": response['propertyValue']['value']['doubleValue'],
            "timestamp": response['propertyValue']['timestamp']['timeInSeconds'],
            "source": "AWS IoT SiteWise"
        }
        
    except Exception as e:
        return {"status": "error", "message": f"SiteWise error: {str(e)}"}

@tool
def get_co2_timeseries(asset_id: str, hours: int = 24) -> Dict[str, Any]:
    """
    Retrieves CO2 emission time-series data for energy optimization analysis.
    Answers queries like: "Chart the CO2 emission for Booth 3 over the last 24 hours."
    """
    try:
        asset_map = {
            "Booth_3": "asset-booth-3-456",
            "Oven_A": "asset-oven-a-123"
        }
        
        sitewise_asset_id = asset_map.get(asset_id)
        
        if not sitewise_asset_id:
            # Mock data for demo
            return {
                "asset_id": asset_id,
                "max_value": 750.5,
                "min_value": 350.2,
                "avg_value": 520.1,
                "unit": "ppm",
                "time_range_hours": hours,
                "source": "Mock Data",
                "time_series_points": [
                    {"timestamp": int(time.time() - 3600*2), "value": 510},
                    {"timestamp": int(time.time() - 3600*1), "value": 650},
                    {"timestamp": int(time.time()), "value": 700}
                ]
            }
        
        end_time = int(time.time())
        start_time = end_time - (hours * 3600)
        
        response = sitewise.get_asset_property_value_history(
            assetId=sitewise_asset_id,
            propertyId="co2-property-id",
            startDate=start_time,
            endDate=end_time
        )
        
        values = [point['value']['doubleValue'] for point in response['assetPropertyValueHistory']]
        
        return {
            "asset_id": asset_id,
            "max_value": max(values) if values else 0,
            "min_value": min(values) if values else 0,
            "avg_value": sum(values) / len(values) if values else 0,
            "unit": "ppm",
            "time_range_hours": hours,
            "source": "AWS IoT SiteWise",
            "data_points": len(values),
            "time_series_points": response['assetPropertyValueHistory']
        }
        
    except Exception as e:
        return {"status": "error", "message": f"CO2 timeseries error: {str(e)}"}

@tool
def get_knowledge_base_answer(query: str) -> Dict[str, Any]:
    """
    KBRetrieverTool: Retrieves information from Bedrock Knowledge Base containing SOPs and manuals.
    Answers queries like: "What is the optimal drying cycle time for Model X?"
    """
    try:
        # Use Bedrock Knowledge Base for RAG
        response = bedrock_runtime.retrieve_and_generate(
            input={
                'text': query
            },
            retrieveAndGenerateConfiguration={
                'type': 'KNOWLEDGE_BASE',
                'knowledgeBaseConfiguration': {
                    'knowledgeBaseId': 'KB_PAINT_SHOP_DOCS_1234',
                    'modelArn': 'arn:aws:bedrock:us-east-1::foundation-model/anthropic.claude-3-sonnet'
                }
            }
        )
        
        return {
            "answer": response['output']['text'],
            "source": "AWS Bedrock Knowledge Base",
            "citations": response.get('citations', [])
        }
        
    except Exception as e:
        # Fallback to mock responses for demo
        if "optimal drying" in query.lower():
            answer = "The Optimal Drying Cycle SOP (v3.1) specifies that for Model X body shells, the oven temperature must maintain 210°C +/- 5°C for 35 minutes to achieve proper curing while minimizing natural gas consumption. Deviations above 215°C are flagged as high energy use."
        elif "energy" in query.lower():
            answer = "Energy optimization guidelines recommend monitoring CO2 emissions below 600 ppm and maintaining oven temperatures within specified ranges to minimize natural gas consumption."
        else:
            answer = "I could not find specific documentation for your query. Please ask about paint shop SOPs, energy optimization, or equipment specifications."
            
        return {
            "answer": answer,
            "source": "Mock Knowledge Base",
            "error": str(e)
        }

# --- PAINTSHOP AGENT CLASS ---

class PaintshopAgent(Agent):
    """
    Paintshop Energy Optimization Agent using Strand Agent framework.
    Entrypoint: agent_definition:PaintshopAgent
    """
    
    def __init__(self):
        super().__init__(
            model_arn="arn:aws:bedrock:us-east-1::foundation-model/anthropic.claude-3-5-sonnet-20240620-v1:0",
            kb_id="KB_PAINT_SHOP_DOCS_1234",
            tools=[get_sitewise_property, get_co2_timeseries, get_knowledge_base_answer]
        )
        
    def system_prompt(self) -> str:
        return """
        You are a specialized AI agent for paint shop energy optimization in car manufacturing.
        
        Your capabilities:
        - Retrieve real-time data from paint shop assets (ovens, spray booths, air handling units)
        - Analyze CO2 emissions and energy consumption patterns
        - Provide guidance based on Standard Operating Procedures (SOPs)
        
        Use your tools to:
        - get_sitewise_property: For current temperature, pressure, or other asset properties
        - get_co2_timeseries: For historical CO2 emission analysis and charting
        - get_knowledge_base_answer: For SOP guidance and energy optimization recommendations
        
        Always provide specific, actionable insights for energy optimization.
        """

# Agent instance for deployment
paintshop_agent = PaintshopAgent()

if __name__ == '__main__':
    # Local testing
    test_queries = [
        "What is the current temperature of Oven A?",
        "Chart the CO2 emission for Booth 3 over the last 24 hours.",
        "What is the optimal drying cycle time for Model X?"
    ]
    
    for query in test_queries:
        print(f"\nQuery: {query}")
        response = paintshop_agent.chat(query)
        print(f"Response: {response}")