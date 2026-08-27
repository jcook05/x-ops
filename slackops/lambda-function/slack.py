import json
import boto3
from boto3.dynamodb.conditions import Key
from urllib.parse import unquote
import os
import util

"""Basic Function to accept Requests from Slack"""
def slackRequest(event, context):
    try:
        # Verify Slack request
        verified = util.verify_slack_request(event, os.environ['slack_key'])
        if not verified:
            return {
                "statusCode": 400,
                "body": json.dumps({
                    "message": "Unauthorized Action.",
                    "function": context.function_name
                })
            }

        data = event.get('body', '')
        datalist = data.split('&')

        ## store users in Parameter Store
        usersname = "/your/users"
        users = util.getParameter(usersname, 'us-west-2')
        ## store authorized slack channels in Parameter Store
        channelsname = "/slack/channels"
        channels = util.getParameter(channelsname, 'us-west-2')
        environments = ['test', 'dev', 'uat']
        channel = ''
        user_name = ''
        response_url = ''
        commands = []
        env = ''
        app = ''

        # Parse incoming Slack data
        for x in datalist:
            xlist = x.split('=')
            if x.startswith("channel_name"):
                channel = xlist[1]
            if x.startswith("user_name"):
                user_name = xlist[1]
            if x.startswith('response_url'):
                response_url = xlist[1]
            if x.startswith('text'):
                commands = xlist[1].split('+')
                if len(commands) != 2:
                    return {
                        "statusCode": 400,
                        "body": json.dumps({
                            "message": "App and Environment are Required.",
                            "function": context.function_name
                        })
                    }
                else:
                    app = commands[0]
                    env = commands[1]
                

        # Validate user, channel, and commands
        if user_name not in users:
            return {
                "statusCode": 400,
                "body": json.dumps({
                    "message": "User is not authorized to perform this action.",
                    "function": context.function_name
                })
            }
        if channel not in channels:
            return {
                "statusCode": 400,
                "body": json.dumps({
                    "message": "Unauthorized Action.",
                    "function": context.function_name
                })
            }
        if env not in environments:
            return {
                "statusCode": 400,
                "body": json.dumps({
                    "message": "Valid Environment values are dev, test and uat.",
                    "function": context.function_name
                })
            }

        # Construct the message
        message = {
            "app": app,
            "env": env,
            "user": user_name,
            "response_url": unquote(response_url)
        }
        
        print("Message:", message)

        # Invoke Lambda function
        client = boto3.client('lambda', region_name='us-west-2')
        client.invoke(
            FunctionName=f'arn:aws:lambda:us-west-2:ACCOUNTID:function:your-{os.environ["STAGE"]}-worker-function',
            InvocationType='Event',
            Payload=json.dumps(message)
        )

        body = {"message": f"Slack Request Received for {app} {env}"}
        return {"statusCode": 200, "body": json.dumps(body)}

    except KeyError as e:
        return {
            "statusCode": 400,
            "body": json.dumps({
                "message": f"Missing key: {str(e)}",
                "function": context.function_name
            })
        }
    except json.JSONDecodeError as e:
        return {
            "statusCode": 400,
            "body": json.dumps({
                "message": f"Invalid JSON format: {str(e)}",
                "function": context.function_name
            })
        }
    except boto3.exceptions.Boto3Error as e:
        return {
            "statusCode": 500,
            "body": json.dumps({
                "message": f"AWS Error: {str(e)}",
                "function": context.function_name
            })
        }
    except Exception as e:
        return {
            "statusCode": 500,
            "body": json.dumps({
                "message": f"Unexpected error occurred: {str(e)}",
                "function": context.function_name
            })
        }
