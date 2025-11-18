import boto3
from botocore.exceptions import ClientError
from botocore.config import Config
from typing import Optional, BinaryIO
import logging
from datetime import datetime, timedelta
import uuid
from app.config import settings

logger = logging.getLogger(__name__)


class S3Service:
    """
    AWS S3 service for photo storage and management.
    """
    
    def __init__(self):
        # Configure boto3 client with timeout settings
        config = Config(
            region_name=settings.AWS_REGION,
            signature_version='s3v4',
            retries={'max_attempts': 3, 'mode': 'standard'}
        )
        
        self.s3_client = boto3.client(
            's3',
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
            config=config
        )
        
        self.bucket_name = settings.AWS_S3_BUCKET_NAME
        
        logger.info(f"S3 service initialized for bucket: {self.bucket_name}")
    
    def upload_photo(
        self,
        file: BinaryIO,
        user_id: str,
        file_extension: str = "jpg",
        content_type: str = "image/jpeg"
    ) -> tuple[str, str]:
        """
        Upload a photo to S3.
        
        Args:
            file: File object to upload
            user_id: User identifier for organizing files
            file_extension: File extension (jpg, png, etc.)
            content_type: MIME type of the file
            
        Returns:
            Tuple of (s3_key, s3_url)
        """
        try:
            # Generate unique filename
            timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
            unique_id = str(uuid.uuid4())[:8]
            s3_key = f"photos/{user_id}/{timestamp}_{unique_id}.{file_extension}"
            
            # Upload to S3
            self.s3_client.upload_fileobj(
                file,
                self.bucket_name,
                s3_key,
                ExtraArgs={
                    'ContentType': content_type,
                    'ServerSideEncryption': 'AES256',
                    'Metadata': {
                        'user_id': user_id,
                        'uploaded_at': datetime.utcnow().isoformat()
                    }
                }
            )
            
            # Generate URL
            s3_url = f"https://{self.bucket_name}.s3.{settings.AWS_REGION}.amazonaws.com/{s3_key}"
            
            logger.info(f"Uploaded photo to S3: {s3_key}")
            return s3_key, s3_url
            
        except ClientError as e:
            logger.error(f"Failed to upload photo to S3: {e}")
            raise Exception(f"Failed to upload photo: {str(e)}")
    
    def upload_thumbnail(
        self,
        file: BinaryIO,
        original_s3_key: str,
        content_type: str = "image/jpeg"
    ) -> tuple[str, str]:
        """
        Upload a thumbnail version of a photo.
        
        Args:
            file: Thumbnail file object
            original_s3_key: S3 key of the original photo
            content_type: MIME type
            
        Returns:
            Tuple of (thumbnail_key, thumbnail_url)
        """
        try:
            # Generate thumbnail key based on original
            thumbnail_key = original_s3_key.replace('/photos/', '/thumbnails/')
            thumbnail_key = thumbnail_key.rsplit('.', 1)[0] + '_thumb.' + thumbnail_key.rsplit('.', 1)[1]
            
            # Upload to S3
            self.s3_client.upload_fileobj(
                file,
                self.bucket_name,
                thumbnail_key,
                ExtraArgs={
                    'ContentType': content_type,
                    'ServerSideEncryption': 'AES256',
                    'Metadata': {
                        'is_thumbnail': 'true',
                        'original_key': original_s3_key
                    }
                }
            )
            
            # Generate URL
            thumbnail_url = f"https://{self.bucket_name}.s3.{settings.AWS_REGION}.amazonaws.com/{thumbnail_key}"
            
            logger.info(f"Uploaded thumbnail to S3: {thumbnail_key}")
            return thumbnail_key, thumbnail_url
            
        except ClientError as e:
            logger.error(f"Failed to upload thumbnail to S3: {e}")
            raise Exception(f"Failed to upload thumbnail: {str(e)}")
    
    def get_presigned_url(
        self,
        s3_key: str,
        expiration: int = 3600
    ) -> str:
        """
        Generate a presigned URL for temporary access to a photo.
        
        Args:
            s3_key: S3 object key
            expiration: URL expiration time in seconds (default 1 hour)
            
        Returns:
            Presigned URL
        """
        try:
            url = self.s3_client.generate_presigned_url(
                'get_object',
                Params={
                    'Bucket': self.bucket_name,
                    'Key': s3_key
                },
                ExpiresIn=expiration
            )
            
            logger.debug(f"Generated presigned URL for: {s3_key}")
            return url
            
        except ClientError as e:
            logger.error(f"Failed to generate presigned URL: {e}")
            raise Exception(f"Failed to generate URL: {str(e)}")
    
    def get_presigned_upload_url(
        self,
        user_id: str,
        file_extension: str = "jpg",
        content_type: str = "image/jpeg",
        expiration: int = 3600
    ) -> tuple[str, str]:
        """
        Generate a presigned URL for direct client-side upload.
        
        Args:
            user_id: User identifier
            file_extension: File extension
            content_type: MIME type
            expiration: URL expiration time in seconds
            
        Returns:
            Tuple of (s3_key, presigned_url)
        """
        try:
            # Generate unique filename
            timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
            unique_id = str(uuid.uuid4())[:8]
            s3_key = f"photos/{user_id}/{timestamp}_{unique_id}.{file_extension}"
            
            # Generate presigned POST URL
            url = self.s3_client.generate_presigned_url(
                'put_object',
                Params={
                    'Bucket': self.bucket_name,
                    'Key': s3_key,
                    'ContentType': content_type
                },
                ExpiresIn=expiration
            )
            
            logger.info(f"Generated presigned upload URL for: {s3_key}")
            return s3_key, url
            
        except ClientError as e:
            logger.error(f"Failed to generate presigned upload URL: {e}")
            raise Exception(f"Failed to generate upload URL: {str(e)}")
    
    def delete_photo(self, s3_key: str) -> bool:
        """
        Delete a photo from S3.
        
        Args:
            s3_key: S3 object key
            
        Returns:
            True if successful
        """
        try:
            self.s3_client.delete_object(
                Bucket=self.bucket_name,
                Key=s3_key
            )
            
            logger.info(f"Deleted photo from S3: {s3_key}")
            return True
            
        except ClientError as e:
            logger.error(f"Failed to delete photo from S3: {e}")
            return False
    
    def delete_photos_batch(self, s3_keys: list[str]) -> tuple[int, int]:
        """
        Delete multiple photos from S3 in batch.
        
        Args:
            s3_keys: List of S3 object keys
            
        Returns:
            Tuple of (successful_count, failed_count)
        """
        try:
            if not s3_keys:
                return 0, 0
            
            # S3 supports deleting up to 1000 objects at once
            successful = 0
            failed = 0
            
            for i in range(0, len(s3_keys), 1000):
                batch = s3_keys[i:i+1000]
                objects = [{'Key': key} for key in batch]
                
                response = self.s3_client.delete_objects(
                    Bucket=self.bucket_name,
                    Delete={'Objects': objects}
                )
                
                successful += len(response.get('Deleted', []))
                failed += len(response.get('Errors', []))
            
            logger.info(f"Batch deleted {successful} photos, {failed} failed")
            return successful, failed
            
        except ClientError as e:
            logger.error(f"Failed to batch delete photos: {e}")
            return 0, len(s3_keys)
    
    def check_photo_exists(self, s3_key: str) -> bool:
        """
        Check if a photo exists in S3.
        
        Args:
            s3_key: S3 object key
            
        Returns:
            True if exists
        """
        try:
            self.s3_client.head_object(
                Bucket=self.bucket_name,
                Key=s3_key
            )
            return True
            
        except ClientError as e:
            if e.response['Error']['Code'] == '404':
                return False
            logger.error(f"Failed to check photo existence: {e}")
            raise
    
    def get_photo_metadata(self, s3_key: str) -> Optional[dict]:
        """
        Get metadata for a photo.
        
        Args:
            s3_key: S3 object key
            
        Returns:
            Dictionary with metadata or None if not found
        """
        try:
            response = self.s3_client.head_object(
                Bucket=self.bucket_name,
                Key=s3_key
            )
            
            return {
                'content_type': response.get('ContentType'),
                'content_length': response.get('ContentLength'),
                'last_modified': response.get('LastModified'),
                'etag': response.get('ETag'),
                'metadata': response.get('Metadata', {})
            }
            
        except ClientError as e:
            if e.response['Error']['Code'] == '404':
                return None
            logger.error(f"Failed to get photo metadata: {e}")
            raise
    
    def copy_photo(self, source_key: str, destination_key: str) -> bool:
        """
        Copy a photo within S3.
        
        Args:
            source_key: Source S3 key
            destination_key: Destination S3 key
            
        Returns:
            True if successful
        """
        try:
            self.s3_client.copy_object(
                Bucket=self.bucket_name,
                CopySource={'Bucket': self.bucket_name, 'Key': source_key},
                Key=destination_key,
                ServerSideEncryption='AES256'
            )
            
            logger.info(f"Copied photo from {source_key} to {destination_key}")
            return True
            
        except ClientError as e:
            logger.error(f"Failed to copy photo: {e}")
            return False


# Global instance
_s3_service = None


def get_s3_service() -> S3Service:
    """
    Get or create the global S3 service instance.
    
    Returns:
        S3Service instance
    """
    global _s3_service
    if _s3_service is None:
        _s3_service = S3Service()
    return _s3_service
