from fastapi import HTTPException, status
from typing import List, Optional, Tuple
from datetime import datetime, date, timedelta, time, timezone
import random
import httpx
import asyncio
import math
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field

from ..repository.branch_repository import BranchRepository
from ..models.branch_model import Branch, BranchCrowdData
from ..schemas.branch_schema import BranchCreate, BranchResponse, BranchCrowdDataResponse
from ..enums.branch_enum import CrowdLevel
from ..config import settings


class OptimalVisitTimePydantic(BaseModel):
    start_time: str = Field(description="Start time of the optimal visit window in HH:MM format")
    end_time: str = Field(description="End time of the optimal visit window in HH:MM format")
    predicted_wait_minutes: int = Field(description="Predicted wait time in minutes during the optimal visit window")


class PredictedCrowdLevelPydantic(BaseModel):
    crowd_level: CrowdLevel = Field(description="Predicted crowd level for the given time")


class PredictedWaitTimePydantic(BaseModel):
    predicted_wait_minutes: int = Field(description="Predicted wait time in minutes for the given crowd level")


# --- C: CrowdPredictionService ---


class CrowdPredictionService:
    """Handles real-time and historical crowd analysis (AI Service interface)."""

    def __init__(self, branch_repo: BranchRepository, settings: settings):
        self.branch_repo = branch_repo
        self.langchain_chat = ChatGroq(
            temperature=0, groq_api_key=settings.GROQ_API_KEY, model_name="llama-3.1-8b-instant")

    # predictCrowdLevel(branchId, dateTime): CrowdLevel (MOCK)
    async def predictCrowdLevel(self, branch_id: int, date_time: datetime) -> CrowdLevel:
        """Predicts the AI crowd level based on historical data and GenAI."""
        
        # Fetch historical data for the branch around the given date_time
        start_date = date_time - timedelta(days=7)
        end_date = date_time + timedelta(days=7)
        historical_data = await self.branch_repo.findHistoricalCrowdData(branch_id, start_date, end_date)

        historical_data_str = "\n".join([
            f"Date: {data.timestamp.date()}, Time: {data.timestamp.time()}, Crowd Level: {data.crowdLevel.value}, Predicted Wait Time: {data.predictedWaitTime} mins"
            for data in historical_data
        ])

        parser = JsonOutputParser(pydantic_object=PredictedCrowdLevelPydantic)

        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are an AI assistant that predicts crowd levels for a bank branch. "
                       "Analyze the provided historical crowd data and predict the crowd level (LOW, MODERATE, HIGH, VERY_HIGH) "
                       "for the given date and time. Provide the response in JSON format."),
            ("user",
             "Historical Crowd Data for Branch {branch_id}:\n{historical_data}\n\n"
             "Based on this data, what is the crowd level for {date_time}? "
             "Provide the crowd level.\n\n{format_instructions}"),
        ])

        chain = prompt | self.langchain_chat | parser

        try:
            response_data = await chain.ainvoke({
                "branch_id": branch_id,
                "historical_data": historical_data_str,
                "date_time": date_time.isoformat(),
                "format_instructions": parser.get_format_instructions(),
            })
            return response_data['crowd_level']
        except Exception as e:
            print(f"Error predicting crowd level with GenAI: {e}")
            # Fallback to mock implementation if AI fails
            hour = date_time.hour
            if 11 <= hour < 14:
                return CrowdLevel.VERY_HIGH
            if 14 <= hour < 16:
                return CrowdLevel.MODERATE
            if 16 <= hour < 18:
                return CrowdLevel.HIGH
            return CrowdLevel.LOW

    # getHistoricalData(branchId, dateRange): List<BranchCrowdData>
    async def getHistoricalData(self, branch_id: int, start_date: datetime, end_date: datetime) -> List[BranchCrowdData]:
        return await self.branch_repo.findHistoricalCrowdData(branch_id, start_date, end_date)

    # updateRealTimeData(branchId, crowdLevel): void
    async def updateRealTimeData(self, branch_id: int, crowd_level: CrowdLevel) -> BranchCrowdData:
        """Creates a new CrowdData record for the current time with GenAI predicted wait time."""
        
        parser = JsonOutputParser(pydantic_object=PredictedWaitTimePydantic)

        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are an AI assistant that predicts wait times for a bank branch based on the current crowd level. "
                       "Predict the wait time in minutes. Provide the response in JSON format."),
            ("user",
             "Given the current crowd level is {crowd_level}, what is the predicted wait time in minutes?\n\n{format_instructions}"),
        ])

        chain = prompt | self.langchain_chat | parser

        predicted_wait_time = 5 # Default fallback
        try:
            response_data = await chain.ainvoke({
                "crowd_level": crowd_level.value,
                "format_instructions": parser.get_format_instructions(),
            })
            predicted_wait_time = response_data['predicted_wait_minutes']
        except Exception as e:
            print(f"Error predicting wait time with GenAI: {e}")
            # Fallback to random if AI fails
            wait_time_map = {
                CrowdLevel.LOW: random.randint(1, 5),
                CrowdLevel.MODERATE: random.randint(5, 15),
                CrowdLevel.HIGH: random.randint(15, 30),
                CrowdLevel.VERY_HIGH: random.randint(30, 60),
            }
            predicted_wait_time = wait_time_map.get(crowd_level, 5)

        new_data = BranchCrowdData(
            branchId=branch_id,
            timestamp=datetime.now(timezone.utc).replace(tzinfo=None),
            crowdLevel=crowd_level,
            predictedWaitTime=predicted_wait_time,
            occupancyRate=random.uniform(0.1, 0.9)
        )
        return await self.branch_repo.saveCrowdData(new_data)

# --- C: BranchService ---


class BranchService:
    """C: BranchService - Handles core branch lookup and optimal visit time."""

    def __init__(self, branch_repo: BranchRepository, crowd_prediction_service: CrowdPredictionService, settings: settings):
        self.branch_repo = branch_repo
        self.crowd_prediction_service = crowd_prediction_service
        self.settings = settings
        self.http_client = httpx.AsyncClient()
        self.langchain_chat = ChatGroq(
            temperature=0, groq_api_key=settings.GROQ_API_KEY, model_name="llama-3.1-8b-instant")

    # save(data: BranchCreate): Branch (Admin CRUD)
    async def save(self, branch_data: BranchCreate) -> Branch:
        new_branch = Branch(**branch_data.model_dump())
        return await self.branch_repo.save(new_branch)

    # getBranchDetails(branchId): Branch
    async def getBranchDetails(self, branch_id: int) -> Branch:
        branch = await self.branch_repo.findById(branch_id)
        if not branch:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Branch not found")

        # Attach latest crowd data before returning
        latest_crowd = await self.branch_repo.getLatestCrowdData(branch_id)

        # Manually attach data for the response schema
        if latest_crowd:
            branch.currentCrowd = latest_crowd  # This requires response schema handling

        return branch

    # getAllBranches(): List[BranchResponse]
    async def getAllBranches(self) -> List[BranchResponse]:
        all_branches = await self.branch_repo.findAll()
        response_list = []

        for branch in all_branches:
            # Attach latest crowd data
            latest_crowd = await self.branch_repo.getLatestCrowdData(branch.branchId)
            
            # Validate SQLAlchemy model -> Pydantic Response
            branch_response = BranchResponse.model_validate(branch)
            
            if latest_crowd:
                branch_response.currentCrowd = BranchCrowdDataResponse.model_validate(latest_crowd)
            
            response_list.append(branch_response)
            
        return response_list

    # getNearbyBranches(lat, lon, radius): List<Branch>
    # FIX: The method signature must return the Pydantic model list
    async def getNearbyBranches(self, lat: float, lon: float, radius: float) -> List[BranchResponse]:
        
        all_branches = await self.branch_repo.findAll()

        
        # This list will store tuples of (Branch model, Calculated Metric Value) for final mapping
        branches_with_metric: List[Tuple[Branch, float]] = []
        
        if not self.settings.GEOAPIFY_API_KEY:
            # --- FALLBACK LOGIC (Haversine Distance) ---
            
            # This is a basic Haversine distance approximation
            def haversine_distance(lat1, lon1, lat2, lon2):
                R = 6371  # Radius of Earth in kilometers
                d_lat = math.radians(lat2 - lat1)
                d_lon = math.radians(lon2 - lon1)
                a = math.sin(d_lat / 2) * math.sin(d_lat / 2) + math.cos(math.radians(lat1)) \
                    * math.cos(math.radians(lat2)) * math.sin(d_lon / 2) * math.sin(d_lon / 2)
                c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
                return R * c

            for branch in all_branches:
                distance = haversine_distance(lat, lon, branch.latitude, branch.longitude)
                
                if distance <= radius: # radius is in km
                    # Store as a tuple: (Branch Model, Distance value)
                    branches_with_metric.append((branch, distance))
            
            # Sort by distance
            branches_with_metric.sort(key=lambda x: x[1])
            
        else:
            # --- API LOGIC (Geoapify Travel Time) - KEPT AS IS ---
            
            # Re-initialize the list for this path (this list should be branches_with_metric directly)
            branches_with_travel_time = [] 
            
            # Prepare tasks for concurrent API calls
            tasks = []
            for branch in all_branches:
                # Geoapify routing endpoint for car travel
                url = f"https://api.geoapify.com/v1/routing?waypoints={lat},{lon}|{branch.latitude},{branch.longitude}&mode=drive&apiKey={self.settings.GEOAPIFY_API_KEY}"
                tasks.append(self.http_client.get(url))
            
            responses = await asyncio.gather(*tasks, return_exceptions=True)

            for i, response in enumerate(responses):
                branch = all_branches[i]
                if isinstance(response, httpx.Response) and response.status_code == 200:
                    data = response.json()
                    # Extract travel time in seconds, convert to minutes
                    if data and 'features' in data and data['features']:
                        properties = data['features'][0]['properties']
                        travel_time_seconds = properties.get('time')
                        if travel_time_seconds is not None:
                            travel_time_minutes = travel_time_seconds / 60
                            if travel_time_minutes <= radius: # radius is in minutes for Geoapify
                                # FIX: Store (Branch Model, Travel Time value) in the metric list
                                branches_with_metric.append((branch, travel_time_minutes))
                        
                else:
                    print(f"Error fetching Geoapify data for branch {branch.branchId}: {response}")
            
            # Sort by travel time
            branches_with_metric.sort(key=lambda x: x[1])

        # --- 3. FINAL MAPPING AND ATTACHMENT (CRITICAL STEP) ---
        # This resolves the 'null' distance error by mapping calculated_metric_value
        final_results: List[BranchResponse] = []
        
        for branch, calculated_metric_value in branches_with_metric:
            
            # Get latest crowd data
            latest_crowd = await self.branch_repo.getLatestCrowdData(branch.branchId)
            
            # 3a. Validate SQLAlchemy model -> Pydantic Response (maps DB fields)
            branch_response = BranchResponse.model_validate(branch)

            # 3b. CRUCIAL FIX: Manually set the dynamic distance field
            branch_response.branch_distance = round(calculated_metric_value, 2)
            
            # 3c. Manually attach crowd data (Pydantic models need explicit validation)
            if latest_crowd:
                branch_response.currentCrowd = BranchCrowdDataResponse.model_validate(latest_crowd)
            
            final_results.append(branch_response)
                
        return final_results
    # getOptimalVisitTime(branchId, date): TimeSlot (MOCK)
    async def getOptimalVisitTime(self, branch_id: int, visit_date: date) -> Tuple[time, time, int]:
        """Predicts the optimal time calculation for a given date using GenAI."""
        
        # Retrieve branch details
        branch = await self.branch_repo.findById(branch_id)
        if not branch:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Branch not found")

        branch_details_str = (
            f"Branch Name: {branch.branchName}\n"
            f"Address: {branch.address}\n"
            f"Working Hours: {branch.workingHours}\n"
            f"Services: {', '.join(branch.services)}\n"
        )

        # Fetch historical data for the branch
        # For simplicity, let's fetch data for a week around the visit date
        start_of_week = visit_date - timedelta(days=visit_date.weekday())
        end_of_week = start_of_week + timedelta(days=6)
        historical_data = await self.crowd_prediction_service.getHistoricalData(
            branch_id, 
            datetime.combine(start_of_week, time.min), 
            datetime.combine(end_of_week, time.max)
        )

        # Format historical data for the prompt
        historical_data_str = "\n".join([
            f"Date: {data.timestamp.date()}, Time: {data.timestamp.time()}, Crowd Level: {data.crowdLevel.value}, Predicted Wait Time: {data.predictedWaitTime} mins"
            for data in historical_data
        ])

        parser = JsonOutputParser(pydantic_object=OptimalVisitTimePydantic)

        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are an AI assistant that predicts optimal branch visit times based on historical crowd data and branch details. "
                       "Analyze the provided information and suggest an optimal time window (start and end time) "
                       "and the predicted wait time for a given date. Provide the response in JSON format."),
            ("user",
             "Branch Details:\n{branch_details}\n\n"
             "Historical Crowd Data for Branch {branch_id}:\n{historical_data}\n\n"
             "Based on this data, what is the optimal visit time for {visit_date}? "
             "Provide the start time, end time, and predicted wait time in minutes.\n\n{format_instructions}"),
        ])

        chain = prompt | self.langchain_chat | parser

        try:
            response_data = await chain.ainvoke({
                "branch_details": branch_details_str,
                "branch_id": branch_id,
                "historical_data": historical_data_str,
                "visit_date": visit_date.isoformat(),
                "format_instructions": parser.get_format_instructions(),
            })

            # Convert string times to datetime.time objects
            optimal_start_time = datetime.strptime(response_data['start_time'], "%H:%M").time()
            optimal_end_time = datetime.strptime(response_data['end_time'], "%H:%M").time()
            predicted_wait_minutes = response_data['predicted_wait_minutes']

            return (optimal_start_time, optimal_end_time, predicted_wait_minutes)

        except Exception as e:
            print(f"Error predicting optimal visit time with GenAI: {e}")
            # Fallback to the mock implementation if AI fails
            return (time(8, 0), time(10, 0), 5)
