import json
from flask import Flask, request, Response
from schema import schema
from database import init_db

app = Flask(__name__)

# Initialize the database tables on startup
init_db()

# ── GraphiQL HTML template ────────────────────────────────────
GRAPHIQL_HTML = '''
<!DOCTYPE html>
<html>
<head>
    <title>Coding Partner Finder — GraphiQL</title>
    <link rel="stylesheet"
          href="https://cdn.jsdelivr.net/npm/graphiql@3.0.6/graphiql.min.css" />
</head>
<body style="margin: 0; overflow: hidden;">
    <div id="graphiql" style="height: 100vh;"></div>

    <script crossorigin
            src="https://cdn.jsdelivr.net/npm/react@18.2.0/umd/react.production.min.js"></script>
    <script crossorigin
            src="https://cdn.jsdelivr.net/npm/react-dom@18.2.0/umd/react-dom.production.min.js"></script>
    <script crossorigin
            src="https://cdn.jsdelivr.net/npm/graphiql@3.0.6/graphiql.min.js"></script>

    <script>
        const fetcher = GraphiQL.createFetcher({ url: '/graphql' });
        const root = ReactDOM.createRoot(document.getElementById('graphiql'));
        root.render(React.createElement(GraphiQL, { fetcher: fetcher }));
    </script>
</body>
</html>
'''


@app.route('/graphql', methods=['GET', 'POST'])
def graphql_endpoint():
    """Handle GraphQL queries — serve GraphiQL on GET, execute queries on POST."""
    if request.method == 'GET':
        return Response(GRAPHIQL_HTML, content_type='text/html')

    # POST — execute the GraphQL query
    data = request.get_json()
    query = data.get('query', '')
    variables = data.get('variables')
    operation_name = data.get('operationName')

    result = schema.execute(
        query,
        variables=variables,
        operation_name=operation_name
    )

    response_data = {}
    if result.data:
        response_data['data'] = result.data
    if result.errors:
        response_data['errors'] = [str(e) for e in result.errors]

    return Response(
        json.dumps(response_data),
        content_type='application/json'
    )


if __name__ == '__main__':
    print("=" * 50)
    print("  Coding Partner Finder — GraphQL Server")
    print("  Open GraphiQL at: http://localhost:4000/graphql")
    print("=" * 50)
    app.run(host='0.0.0.0', port=4000, debug=True)
