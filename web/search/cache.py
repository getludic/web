"""Upload of the search index to S3, used only by the deploy.

The app builds the index when it starts and does not read this copy. Versions
deployed before this change do, also after a rollback, so the deploy still
uploads it.
"""

import logging
import pickle

from .index import Index

logger = logging.getLogger(__name__)

_CACHE_KEY = "search_index.pkl"


def save_to_s3(index: Index, bucket: str) -> None:
    import boto3  # type: ignore[import-untyped]

    boto3.client("s3").put_object(
        Bucket=bucket, Key=_CACHE_KEY, Body=pickle.dumps(index)
    )
    logger.info("Search index uploaded to s3://%s/%s", bucket, _CACHE_KEY)
