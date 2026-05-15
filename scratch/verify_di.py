import asyncio
import os
from application.container import Container

async def verify_di():
    print("--- Verifying DI Container ---")
    os.environ["USE_MOCK_SERVICES"] = "true"
    
    container = Container()
    
    # Test Infrastructure
    print(f"Metrics: {container.metrics()}")
    print(f"Logger: {container.logger()}")
    print(f"Message Queue: {container.message_queue()}")
    
    # Test Services
    print(f"Crawler: {container.crawler()}")
    print(f"Video Editor: {container.video_editor()}")
    
    # Test Repositories
    # Note: db_session is a resource, it might need to be initialized
    print(f"Video Repo: {container.video_repository()}")
    print(f"Account Repo: {container.account_repository()}")
    
    # Test Use Cases
    print(f"Video Use Case: {container.video_processing_use_case()}")
    print(f"Batch Use Case: {container.batch_processing_use_case()}")
    print(f"Account Use Case: {container.account_management_use_case()}")
    
    print("\n--- DI Container Verified Successfully ---")

if __name__ == "__main__":
    asyncio.run(verify_di())
