import json
import boto3

s3 = boto3.client('s3')
BUCKET_NAME = 'equipmentloans-harum'

def lambda_handler(event, context):
    http_ctx = event.get('requestContext', {}).get('http', {})
    method = http_ctx.get('method', 'GET')
    
    # Ambil rawPath (misal: /loans/LN-001)
    raw_path = event.get('rawPath', '').strip('/')
    path_parts = raw_path.split('/') if raw_path else []
    
    # Ambil loanId baik dari URL (/loans/LN-001) maupun query/body
    loan_id = path_parts[1] if len(path_parts) > 1 else None
    
    try:
        # GET /loans -> Ambil semua catatan
        if method == 'GET':
            response_s3 = s3.list_objects_v2(Bucket=BUCKET_NAME, Prefix='loans/')
            items = []
            if 'Contents' in response_s3:
                for obj in response_s3['Contents']:
                    if obj['Key'].endswith('.json'):
                        file_obj = s3.get_object(Bucket=BUCKET_NAME, Key=obj['Key'])
                        content = json.loads(file_obj['Body'].read().decode('utf-8'))
                        items.append(content)
            return response(200, items)
            
        # POST /loans -> Tambah catatan baru
        elif method == 'POST':
            body = json.loads(event.get('body', '{}'))
            target_id = body.get('loanId')
            if not target_id:
                return response(400, {'error': 'loanId is required in body'})
                
            key = f"loans/{target_id}.json"
            s3.put_object(
                Bucket=BUCKET_NAME,
                Key=key,
                Body=json.dumps(body),
                ContentType='application/json'
            )
            return response(201, {'message': 'Loan recorded successfully', 'data': body})
            
        # PUT /loans/{loanId} -> Update status peminjaman
        elif method == 'PUT':
            body = json.loads(event.get('body', '{}'))
            target_id = loan_id or body.get('loanId')
            if not target_id:
                return response(400, {'error': 'loanId is required'})
                
            key = f"loans/{target_id}.json"
            file_obj = s3.get_object(Bucket=BUCKET_NAME, Key=key)
            existing_data = json.loads(file_obj['Body'].read().decode('utf-8'))
            existing_data['status'] = body.get('status', 'RETURNED')
            
            s3.put_object(
                Bucket=BUCKET_NAME,
                Key=key,
                Body=json.dumps(existing_data),
                ContentType='application/json'
            )
            return response(200, {'message': f'Loan {target_id} updated successfully', 'data': existing_data})
            
        # DELETE /loans/{loanId} -> Hapus catatan
        elif method == 'DELETE':
            target_id = loan_id
            if not target_id:
                return response(400, {'error': 'loanId is required in path'})
                
            key = f"loans/{target_id}.json"
            s3.delete_object(Bucket=BUCKET_NAME, Key=key)
            return response(200, {'message': f'Loan {target_id} deleted successfully'})
            
        return response(400, {'error': f'Unsupported HTTP method: {method}'})
    except Exception as e:
        return response(500, {'error': str(e)})

def response(status_code, body):
    return {
        'statusCode': status_code,
        'headers': {'Content-Type': 'application/json'},
        'body': json.dumps(body)
    }