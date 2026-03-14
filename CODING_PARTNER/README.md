# Coding Partner Finder

## 🎯 Project Goal
Develop a GraphQL API to match students with coding partners based on programming language interests and schedule availability.

## 🗄️ Database Models
The system relies on 5 core models:
- **Student**: `(id, name, email)`
- **Language**: `(id, name, category)`
  - *Categories*: `frontend`, `backend`, `AI`
- **Availability**: `(id, student_id, day, time_slot)`
- **MatchRequest**: `(id, requester_id, language_id, status)`
  - *Statuses*: `pending`, `matched`, `cancelled`
- **Partnership**: `(id, student1_id, student2_id, language_id, status)`
  - *Statuses*: `active`, `cancelled`

## 🧪 Expected Test Cases / Features
1. **Language filter**: Fetch students interested in a specific programming language.
2. **Availability match**: Automatically match students requesting the same language only if their availabilities overlap.
3. **Partnership creation**: Successfully create a Partnership record between two students when an availability match is found.
4. **Duplicate prevention**: Prevent students from submitting multiple pending requests for the same language, and prevent duplicate partnerships.
5. **Status update**: Update MatchRequest statuses from `pending` to `matched` when a partnership is formed.
6. **Match history**: Retrieve the history of partnerships for a given student.

## 🔍 GraphQL API Usage

### Test Queries
Fetch students by their language interest (Language Filter):
```graphql
query { 
  students(languageId: 1) { 
    name 
  } 
}
```

Fetch match history for a student:
```graphql
query {
  partnerships(studentId: 1) {
    id
    language { name }
    student1 { name }
    student2 { name }
  }
}
```

### Test Mutations
Request a coding partner:
```graphql
mutation { 
  requestPartner(input: { requesterId: 1, languageId: 1 }) { 
    id 
    status
    message
    partnershipId
  } 
}
```

## 🛠️ Tech Stack & Setup
- **Python (Flask)**
- **GraphQL (Graphene)**
- **SQLite3**

### Getting Started
1. **Initialize the database with sample data:**
   ```bash
   python seed.py
   ```
2. **Start the GraphQL Server:**
   ```bash
   python app.py
   ```
3. **Access GraphiQL Interface:**
   Open your browser and navigate to `http://localhost:4000/graphql` to test the API.
