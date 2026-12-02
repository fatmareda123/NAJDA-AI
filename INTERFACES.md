\# NAJDA AI — Service Integration Contract



\## M3: AI Service



Module: `ai\_service.py`



\### Function



```python

analyze\_incident(

&#x20;   description: str,

&#x20;   location: str | None,

&#x20;   people\_affected: str | int | None

) -> dict

```



\### Input

\- `description`: Required incident description.

\- `location`: Optional reported location.

\- `people\_affected`: Optional number or description of affected people.



\### Successful Output



Returns a Python dictionary containing:



\- `incident\_type`

\- `severity`

\- `risk\_factors`

\- `required\_resource\_types`

\- `missing\_information`

\- `response\_plan`

\- `public\_safety\_advice`



\### Allowed Values



Incident type:

\- Fire

\- Road Accident

\- Earthquake

\- Flood

\- Other



Severity:

\- Low

\- Medium

\- High

\- Critical

\- Unknown



\### Error Handling



Raises `IncidentAnalysisError` when:

\- Required input is invalid.

\- Gemini API request fails.

\- Network request times out.

\- Gemini returns an empty response.

\- Response fails Pydantic validation.



\### Responsibilities



M3 is responsible for:

\- Gemini API communication.

\- Incident analysis.

\- Structured output.

\- Input and output validation.

\- AI recommendations.



M3 does not:

\- Search the database.

\- Confirm resource availability.

\- Dispatch emergency vehicles.

\- Make final emergency decisions.



\### Integration Example



```python

from ai\_service import analyze\_incident, IncidentAnalysisError



try:

&#x20;   result = analyze\_incident(

&#x20;       description="A fuel truck overturned and caught fire.",

&#x20;       location="El Warraq Ring Road",

&#x20;       people\_affected=10

&#x20;   )



except IncidentAnalysisError as e:

&#x20;   print("AI Analysis Failed:", e)

```



\### Client Lifecycle



Call `close\_ai\_service()` when the application shuts down, not after every incident.

