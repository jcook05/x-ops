import boto3
import hashlib
import hmac
import base64

""" Method to Get Secure Parameter """
def getParameter(pname, region):
    client = boto3.client('ssm', region_name=region)
    response = client.get_parameter(
    Name=pname,
    WithDecryption=False)
    return response["Parameter"]["Value"]

"""Method to verify slack signature"""
def verify_slack_request(event: dict, slack_signing_secret: str) -> bool:

    slack_signature = event['headers']['X-Slack-Signature']
    slack_time = event['headers']['X-Slack-Request-Timestamp']
    body = event['body']
    if event['isBase64Encoded']  == "True":
        body = base64.b64decode(body).decode("utf-8")

    base_string = f'v0:{slack_time}:{body}'.encode('utf-8')

    slack_signing_secret = bytes(slack_signing_secret, 'utf-8')

    my_signature = 'v0=' + hmac.new(
        slack_signing_secret, base_string, hashlib.sha256
    ).hexdigest()

    result = hmac.compare_digest(my_signature, slack_signature)
    if not result:
        print('Verification failed. my_signature: ')
        print(f'{my_signature} != {slack_signature}')
        error = 'Verification failed. my_signature: ' + f'{my_signature} != {slack_signature}'
        message = {"message": error}
        return message

    return result
