# AWS Deployment Guide - Paintshop Energy Optimization Agent

## Prerequisites

1. **AWS Account** with appropriate permissions
2. **AWS CLI** configured with credentials
3. **Required IAM Permissions:**
   - AmazonBedrockFullAccess
   - IAMFullAccess (or specific role creation permissions)
   - AWSLambdaFullAccess
   - AmazonS3FullAccess

## Step 1: Enable Bedrock Models

1. Go to **AWS Bedrock Console** → **Model access**
2. Click **Request model access**
3. Enable these models:
   - `Anthropic Claude 3.5 Sonnet`
   - `Amazon Titan Embeddings G1 - Text`
4. Wait for approval (usually instant)

## Step 2: Create S3 Bucket for Knowledge Base

### Via AWS Console (Recommended):
1. Go to **S3 Console** → **Create bucket**
2. **Bucket name**: `paintshop-kb-docs-031434531819` (use your account ID)
3. **Region**: `us-east-1`
4. Click **Create bucket**
5. Upload files from `knowledge_base/` folder

### Via CLI (if you have permissions):
```bash
aws s3 mb s3://paintshop-kb-docs-031434531819 --region us-east-1
aws s3 cp knowledge_base\ s3://paintshop-kb-docs-031434531819/ --recursive
```

## Step 3: Create IAM Role for Knowledge Base

1. Go to **IAM Console** → **Roles** → **Create role**
2. **Trusted entity**: AWS service → Bedrock
3. **Permissions**: Attach these policies:
   - `AmazonBedrockFullAccess`
   - `AmazonS3ReadOnlyAccess`
4. **Role name**: `BedrockKnowledgeBaseRole`
5. **Copy the Role ARN** for later use

## Step 4: Create Knowledge Base

1. Go to **Bedrock Console** → **Knowledge bases** → **Create**
2. **Name**: `PaintshopKnowledgeBase`
3. **Description**: `SOPs and manuals for paint shop operations`
4. **IAM Role**: Select `BedrockKnowledgeBaseRole`
5. **Data source**: Amazon S3
6. **S3 URI**: `s3://your-bucket-name/`
7. **Embeddings model**: `Amazon Titan Embeddings G1 - Text`
8. **Vector database**: Amazon OpenSearch Serverless (default)
9. Click **Create** and wait for completion
10. **Copy the Knowledge Base ID** (e.g., `KB_PAINT_SHOP_DOCS_1234`)

## Step 5: Create Lambda Function for Agent Tools

1. Go to **Lambda Console** → **Create function**
2. **Function name**: `PaintshopAgentTools`
3. **Runtime**: `Python 3.11`
4. **Architecture**: `x86_64`
5. **Execution role**: Create new role with basic Lambda permissions

### Upload Code:
1. Upload `agent-deployment.zip` (created by running `python deploy_manual.py`)
2. **Handler**: `agent_definition.lambda_handler`
3. **Timeout**: 30 seconds
4. **Memory**: 512 MB

### Add Environment Variables:
- `KB_ID`: Your Knowledge Base ID
- `REGION`: `us-east-1`

### Add Permissions:
Attach these policies to Lambda execution role:
- `AmazonBedrockFullAccess`
- `AmazonIoTSiteWiseReadOnlyAccess`

## Step 6: Create Bedrock Agent

1. Go to **Bedrock Console** → **Agents** → **Create Agent**
2. **Agent name**: `PaintshopEnergyAgent`
3. **Description**: `Intelligent agent for paint shop energy optimization`
4. **Model**: `Anthropic Claude 3.5 Sonnet`
5. **Instructions**:
   ```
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
   ```

## Step 7: Add Action Group to Agent

1. In your Bedrock Agent, click **Add Action Group**
2. **Action group name**: `PaintshopTools`
3. **Description**: `Tools for accessing real-time data and knowledge base`
4. **Lambda function**: Select `PaintshopAgentTools`
5. **Action group invocation**: Select your Lambda function
6. **Action group schema**: Choose **Define with function details**
7. **Function details**: Let Bedrock auto-generate from Lambda function

## Step 8: Associate Knowledge Base

1. In your Bedrock Agent, go to **Knowledge bases**
2. Click **Associate knowledge base**
3. Select your `PaintshopKnowledgeBase`
4. **Instructions**: `Use this knowledge base to answer questions about SOPs, safety guidelines, and energy optimization procedures.`

## Step 9: Test and Deploy Agent

1. **Test** your agent in the Bedrock console
2. Try queries like:
   - "What is the current temperature of Oven A?"
   - "What are the safety guidelines?"
3. Once satisfied, click **Deploy**
4. **Copy the Agent ID and Alias ID**

## Step 10: Create API Gateway (Optional)

If you want a REST API endpoint:

1. Go to **API Gateway Console** → **Create API**
2. **REST API** → **Build**
3. **API name**: `PaintshopAgentAPI`
4. Create resource and method (POST)
5. **Integration type**: AWS Service
6. **AWS Service**: Bedrock Agent Runtime
7. **HTTP method**: POST
8. **Action**: InvokeAgent
9. Deploy API and copy the endpoint URL

## Step 11: Update Streamlit App

1. Update `AGENT_ENDPOINT_URL` in `streamlit_ui.py`:
   ```python
   AGENT_ENDPOINT_URL = "https://your-api-id.execute-api.us-east-1.amazonaws.com/prod"
   ```

2. Or use direct Bedrock Agent invocation:
   ```python
   import boto3
   bedrock_agent = boto3.client('bedrock-agent-runtime')
   
   response = bedrock_agent.invoke_agent(
       agentId='YOUR_AGENT_ID',
       agentAliasId='YOUR_ALIAS_ID',
       sessionId='session-123',
       inputText=user_input
   )
   ```

## Step 12: Deploy Streamlit App

### Option A: Local Deployment
```bash
streamlit run streamlit_ui.py
```

### Option B: AWS EC2
1. Launch EC2 instance
2. Install dependencies: `pip install -r requirements.txt`
3. Run: `streamlit run streamlit_ui.py --server.port 8501`
4. Access via EC2 public IP:8501

### Option C: AWS ECS/Fargate
1. Create Dockerfile
2. Build and push to ECR
3. Create ECS service
4. Configure load balancer

## Verification Steps

1. **Test Knowledge Base**: Query about SOPs
2. **Test Real-time Data**: Ask for temperature readings
3. **Test Charts**: Request CO2 emission charts
4. **Check Notifications**: Verify agent invocation messages

## Troubleshooting

- **Permission Errors**: Check IAM roles and policies
- **Model Access**: Ensure Bedrock models are enabled
- **Timeout Issues**: Increase Lambda timeout
- **Knowledge Base**: Verify S3 bucket access and sync status

## Cost Considerations

- **Bedrock Agent**: Pay per request
- **Knowledge Base**: Storage and query costs
- **Lambda**: Pay per invocation
- **S3**: Storage costs for documents
- **API Gateway**: Pay per API call (if used)

## Security Best Practices

- Use least privilege IAM policies
- Enable CloudTrail logging
- Encrypt S3 buckets
- Use VPC endpoints for private access
- Implement API throttling