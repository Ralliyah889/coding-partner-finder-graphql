import graphene
from database import get_db


# ═══════════════════════════════════════════════════════════════
#  GraphQL Object Types
# ═══════════════════════════════════════════════════════════════

class AvailabilityType(graphene.ObjectType):
    id = graphene.Int()
    student_id = graphene.Int()
    day = graphene.String()
    time_slot = graphene.String()


class LanguageType(graphene.ObjectType):
    id = graphene.Int()
    name = graphene.String()
    category = graphene.String()


class StudentType(graphene.ObjectType):
    id = graphene.Int()
    name = graphene.String()
    email = graphene.String()
    availability = graphene.List(AvailabilityType)
    partnerships = graphene.List(lambda: PartnershipType)

    def resolve_availability(self, info):
        conn = get_db()
        rows = conn.execute(
            'SELECT * FROM Availability WHERE student_id = ?', (self.id,)
        ).fetchall()
        conn.close()
        return [AvailabilityType(**dict(r)) for r in rows]

    def resolve_partnerships(self, info):
        conn = get_db()
        rows = conn.execute(
            'SELECT * FROM Partnership WHERE student1_id = ? OR student2_id = ?',
            (self.id, self.id)
        ).fetchall()
        conn.close()
        return [PartnershipType(**dict(r)) for r in rows]


class MatchRequestType(graphene.ObjectType):
    id = graphene.Int()
    requester_id = graphene.Int()
    language_id = graphene.Int()
    status = graphene.String()


class PartnershipType(graphene.ObjectType):
    id = graphene.Int()
    student1_id = graphene.Int()
    student2_id = graphene.Int()
    language_id = graphene.Int()
    status = graphene.String()
    student1 = graphene.Field(StudentType)
    student2 = graphene.Field(StudentType)
    language = graphene.Field(LanguageType)

    def resolve_student1(self, info):
        conn = get_db()
        row = conn.execute(
            'SELECT * FROM Student WHERE id = ?', (self.student1_id,)
        ).fetchone()
        conn.close()
        return StudentType(**dict(row)) if row else None

    def resolve_student2(self, info):
        conn = get_db()
        row = conn.execute(
            'SELECT * FROM Student WHERE id = ?', (self.student2_id,)
        ).fetchone()
        conn.close()
        return StudentType(**dict(row)) if row else None

    def resolve_language(self, info):
        conn = get_db()
        row = conn.execute(
            'SELECT * FROM Language WHERE id = ?', (self.language_id,)
        ).fetchone()
        conn.close()
        return LanguageType(**dict(row)) if row else None


# ═══════════════════════════════════════════════════════════════
#  Queries
# ═══════════════════════════════════════════════════════════════

class Query(graphene.ObjectType):
    students = graphene.List(StudentType, language_id=graphene.Int(required=True))
    partnerships = graphene.List(PartnershipType, student_id=graphene.Int(required=True))

    def resolve_students(self, info, language_id):
        """Return students interested in a specific language (via MatchRequests)."""
        conn = get_db()
        rows = conn.execute('''
            SELECT DISTINCT s.* FROM Student s
            JOIN MatchRequest mr ON s.id = mr.requester_id
            WHERE mr.language_id = ?
        ''', (language_id,)).fetchall()
        conn.close()
        return [StudentType(**dict(r)) for r in rows]

    def resolve_partnerships(self, info, student_id):
        """Return partnership history for a specific student."""
        conn = get_db()
        rows = conn.execute('''
            SELECT * FROM Partnership
            WHERE student1_id = ? OR student2_id = ?
        ''', (student_id, student_id)).fetchall()
        conn.close()
        return [PartnershipType(**dict(r)) for r in rows]


# ═══════════════════════════════════════════════════════════════
#  Mutations
# ═══════════════════════════════════════════════════════════════

class PartnerRequestInput(graphene.InputObjectType):
    requester_id = graphene.Int(required=True)
    language_id = graphene.Int(required=True)


class RequestPartner(graphene.Mutation):
    class Arguments:
        input = PartnerRequestInput(required=True)

    id = graphene.Int()
    status = graphene.String()
    message = graphene.String()
    partnership_id = graphene.Int()

    def mutate(self, info, input):
        conn = get_db()
        cursor = conn.cursor()

        requester_id = input.requester_id
        language_id = input.language_id

        # ── Validation: prevent duplicate pending requests ────
        existing = cursor.execute('''
            SELECT id FROM MatchRequest
            WHERE requester_id = ? AND language_id = ? AND status = 'pending'
        ''', (requester_id, language_id)).fetchone()

        if existing:
            conn.close()
            return RequestPartner(
                id=existing['id'],
                status='pending',
                message='Duplicate request — you already have a pending request for this language.'
            )

        # ── Find a pending request from another student for the same language ──
        pending = cursor.execute('''
            SELECT * FROM MatchRequest
            WHERE language_id = ? AND status = 'pending' AND requester_id != ?
        ''', (language_id, requester_id)).fetchall()

        matched_request = None

        for req in pending:
            other_id = req['requester_id']

            # Check for overlapping availability
            overlap = cursor.execute('''
                SELECT a1.day, a1.time_slot FROM Availability a1
                JOIN Availability a2
                  ON a1.day = a2.day AND a1.time_slot = a2.time_slot
                WHERE a1.student_id = ? AND a2.student_id = ?
            ''', (requester_id, other_id)).fetchone()

            if overlap:
                matched_request = req
                break

        # ── Insert the new request ────────────────────────────
        cursor.execute('''
            INSERT INTO MatchRequest (requester_id, language_id, status)
            VALUES (?, ?, 'pending')
        ''', (requester_id, language_id))
        new_request_id = cursor.lastrowid

        if matched_request:
            # ── Prevent duplicate partnerships ────────────────
            s1 = min(requester_id, matched_request['requester_id'])
            s2 = max(requester_id, matched_request['requester_id'])

            dup_partnership = cursor.execute('''
                SELECT id FROM Partnership
                WHERE student1_id = ? AND student2_id = ? AND language_id = ?
            ''', (s1, s2, language_id)).fetchone()

            if dup_partnership:
                conn.commit()
                conn.close()
                return RequestPartner(
                    id=new_request_id,
                    status='pending',
                    message='Partnership already exists between these students for this language.'
                )

            # ── Create partnership ────────────────────────────
            cursor.execute('''
                INSERT INTO Partnership (student1_id, student2_id, language_id, status)
                VALUES (?, ?, ?, 'active')
            ''', (s1, s2, language_id))
            partnership_id = cursor.lastrowid

            # ── Update both requests to matched ───────────────
            cursor.execute(
                "UPDATE MatchRequest SET status = 'matched' WHERE id = ?",
                (new_request_id,)
            )
            cursor.execute(
                "UPDATE MatchRequest SET status = 'matched' WHERE id = ?",
                (matched_request['id'],)
            )

            conn.commit()
            conn.close()
            return RequestPartner(
                id=new_request_id,
                status='matched',
                message='Match found! Partnership created.',
                partnership_id=partnership_id
            )

        # ── No match yet — stay pending ───────────────────────
        conn.commit()
        conn.close()
        return RequestPartner(
            id=new_request_id,
            status='pending',
            message='Request submitted. Waiting for a matching partner.'
        )


class Mutation(graphene.ObjectType):
    request_partner = RequestPartner.Field()


# ═══════════════════════════════════════════════════════════════
#  Schema
# ═══════════════════════════════════════════════════════════════

schema = graphene.Schema(query=Query, mutation=Mutation)
