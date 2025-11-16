"""
MongoDB Tool Wrappers for MCP
Provides async CRUD operations for MongoDB collections.
"""
from motor.motor_asyncio import AsyncIOMotorClient
from typing import Dict, Any, List, Optional
import os
import logging

logger = logging.getLogger(__name__)

# MongoDB client setup
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
MONGO_DB_NAME = os.getenv("MONGO_DB_NAME", "demo_db")

client: Optional[AsyncIOMotorClient] = None
db = None


def get_db():
    """Get or create MongoDB database connection."""
    global client, db
    if client is None:
        client = AsyncIOMotorClient(MONGO_URI)
        db = client[MONGO_DB_NAME]
        logger.info(f"Connected to MongoDB: {MONGO_URI}/{MONGO_DB_NAME}")
    return db


async def mongo_find(
    collection: str,
    query: Dict[str, Any],
    limit: int = 10,
    skip: int = 0
) -> List[Dict[str, Any]]:
    """
    Find documents in a MongoDB collection.

    Args:
        collection: Collection name
        query: MongoDB query filter
        limit: Maximum number of documents to return
        skip: Number of documents to skip

    Returns:
        List of matching documents
    """
    database = get_db()
    coll = database[collection]

    cursor = coll.find(query).skip(skip).limit(limit)
    docs = []

    async for doc in cursor:
        # Convert ObjectId to string for JSON serialization
        if '_id' in doc:
            doc['_id'] = str(doc['_id'])
        docs.append(doc)

    logger.info(
        f"mongo_find: collection={collection}, found {len(docs)} documents"
    )
    return docs


async def mongo_insert_one(
    collection: str,
    document: Dict[str, Any]
) -> Dict[str, str]:
    """
    Insert a single document into a MongoDB collection.

    Args:
        collection: Collection name
        document: Document to insert

    Returns:
        Dictionary with inserted_id
    """
    database = get_db()
    coll = database[collection]

    result = await coll.insert_one(document)
    inserted_id = str(result.inserted_id)

    logger.info(
        f"mongo_insert_one: collection={collection}, id={inserted_id}"
    )
    return {"inserted_id": inserted_id}


async def mongo_insert_many(
    collection: str,
    documents: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """
    Insert multiple documents into a MongoDB collection.

    Args:
        collection: Collection name
        documents: List of documents to insert

    Returns:
        Dictionary with inserted_ids
    """
    database = get_db()
    coll = database[collection]

    result = await coll.insert_many(documents)
    inserted_ids = [str(id) for id in result.inserted_ids]

    logger.info(
        f"mongo_insert_many: collection={collection}, count={len(inserted_ids)}"
    )
    return {"inserted_ids": inserted_ids, "count": len(inserted_ids)}


async def mongo_update_one(
    collection: str,
    query: Dict[str, Any],
    update: Dict[str, Any]
) -> Dict[str, int]:
    """
    Update a single document in a MongoDB collection.

    Args:
        collection: Collection name
        query: Query filter to find document
        update: Update operations (must use $ operators)

    Returns:
        Dictionary with matched_count and modified_count
    """
    database = get_db()
    coll = database[collection]

    result = await coll.update_one(query, update)

    logger.info(
        f"mongo_update_one: collection={collection}, "
        f"matched={result.matched_count}, modified={result.modified_count}"
    )
    return {
        "matched_count": result.matched_count,
        "modified_count": result.modified_count
    }


async def mongo_delete_one(
    collection: str,
    query: Dict[str, Any]
) -> Dict[str, int]:
    """
    Delete a single document from a MongoDB collection.

    Args:
        collection: Collection name
        query: Query filter to find document to delete

    Returns:
        Dictionary with deleted_count
    """
    database = get_db()
    coll = database[collection]

    result = await coll.delete_one(query)

    logger.info(
        f"mongo_delete_one: collection={collection}, "
        f"deleted={result.deleted_count}"
    )
    return {"deleted_count": result.deleted_count}


async def mongo_count_documents(
    collection: str,
    query: Dict[str, Any]
) -> Dict[str, int]:
    """
    Count documents matching a query in a MongoDB collection.

    Args:
        collection: Collection name
        query: Query filter

    Returns:
        Dictionary with count
    """
    database = get_db()
    coll = database[collection]

    count = await coll.count_documents(query)

    logger.info(
        f"mongo_count_documents: collection={collection}, count={count}"
    )
    return {"count": count}


# Tool schemas for MCP registration
MONGO_TOOLS_SCHEMA = {
    "mongo.find": {
        "description": "Find documents in a MongoDB collection",
        "inputs": {
            "collection": {"type": "string", "required": True},
            "query": {"type": "object", "required": True},
            "limit": {"type": "integer", "default": 10},
            "skip": {"type": "integer", "default": 0}
        },
        "outputs": {
            "documents": {"type": "array"}
        }
    },
    "mongo.insert_one": {
        "description": "Insert a single document into a MongoDB collection",
        "inputs": {
            "collection": {"type": "string", "required": True},
            "document": {"type": "object", "required": True}
        },
        "outputs": {
            "inserted_id": {"type": "string"}
        }
    },
    "mongo.insert_many": {
        "description": "Insert multiple documents into a MongoDB collection",
        "inputs": {
            "collection": {"type": "string", "required": True},
            "documents": {"type": "array", "required": True}
        },
        "outputs": {
            "inserted_ids": {"type": "array"},
            "count": {"type": "integer"}
        }
    },
    "mongo.update_one": {
        "description": "Update a single document in a MongoDB collection",
        "inputs": {
            "collection": {"type": "string", "required": True},
            "query": {"type": "object", "required": True},
            "update": {"type": "object", "required": True}
        },
        "outputs": {
            "matched_count": {"type": "integer"},
            "modified_count": {"type": "integer"}
        }
    },
    "mongo.delete_one": {
        "description": "Delete a single document from a MongoDB collection",
        "inputs": {
            "collection": {"type": "string", "required": True},
            "query": {"type": "object", "required": True}
        },
        "outputs": {
            "deleted_count": {"type": "integer"}
        }
    },
    "mongo.count_documents": {
        "description": "Count documents matching a query in a MongoDB collection",
        "inputs": {
            "collection": {"type": "string", "required": True},
            "query": {"type": "object", "required": True}
        },
        "outputs": {
            "count": {"type": "integer"}
        }
    }
}
