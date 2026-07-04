from neo4j import GraphDatabase

from app.core.settings import settings
from app.models.graph_context import (
    GraphContext,
    GraphNode,
    GraphEdge,
)


class Neo4jRepository:

    _instance = None

    def __new__(cls):

        if cls._instance is None:

            cls._instance = super().__new__(cls)

        return cls._instance

    def __init__(self):

        if hasattr(self, "_initialized"):
            return

        self.driver = GraphDatabase.driver(
            settings.neo4j_uri,
            auth=(
                settings.neo4j_username,
                settings.neo4j_password,
            ),
        )

        self._initialized = True

    def close(self):

        if hasattr(self, "driver"):

            self.driver.close()

            self._initialized = False

            Neo4jRepository._instance = None

    def execute(
        self,
        query,
        **params,
    ):

        with self.driver.session() as session:

            session.run(
                query,
                **params,
            )

    def merge_function(
        self,
        repository_id: str,
        qualified_name: str,
        name: str,
        embedding: list[float] | None = None,
        source_code: str | None = None,
    ):

        module = ".".join(
            qualified_name.split(".")[:-1]
        )

        self.execute(
            """
            MERGE (f:Function {
                repository_id: $repository_id,
                qualified_name: $qualified_name
            })

            SET
                f.name = $name,
                f.module = $module,
                f.embedding = $embedding,
                f.source_code = $source_code
            """,
            repository_id=repository_id,
            qualified_name=qualified_name,
            name=name,
            module=module,
            embedding=embedding,
            source_code=source_code,
        )

    def merge_class(
        self,
        repository_id: str,
        qualified_name: str,
        name: str,
        embedding: list[float] | None = None,
        source_code: str | None = None,
    ):

        module = ".".join(
            qualified_name.split(".")[:-1]
        )

        self.execute(
            """
            MERGE (c:Class {
                repository_id: $repository_id,
                qualified_name: $qualified_name
            })

            SET
                c.name = $name,
                c.module = $module,
                c.embedding = $embedding,
                c.source_code = $source_code
            """,
            repository_id=repository_id,
            qualified_name=qualified_name,
            name=name,
            module=module,
            embedding=embedding,
            source_code=source_code,
        )

    def merge_external_function(
        self,
        repository_id: str,
        qualified_name: str,
        embedding: list[float] | None = None,
    ):

        name = qualified_name.split(".")[-1]

        module = ".".join(
            qualified_name.split(".")[:-1]
        )

        package = qualified_name.split(".")[0]

        self.execute(
            """
            MERGE (e:ExternalFunction {
                repository_id: $repository_id,
                qualified_name: $qualified_name
            })

            SET
                e.name = $name,
                e.module = $module,
                e.package = $package,
                e.embedding = $embedding
            """,
            repository_id=repository_id,
            qualified_name=qualified_name,
            name=name,
            module=module,
            package=package,
            embedding=embedding,
        )

    def merge_call(
        self,
        repository_id: str,
        source: str,
        target: str,
    ):

        self.execute(
            """
            MATCH (s {
                repository_id: $repository_id,
                qualified_name: $source
            })

            MATCH (t {
                repository_id: $repository_id,
                qualified_name: $target
            })

            MERGE (s)-[:CALLS]->(t)
            """,
            repository_id=repository_id,
            source=source,
            target=target,
        )
    def merge_file(
        self,
        repository_id: str,
        path: str,
    ):

        self.execute(
            """
            MERGE (f:File {
                repository_id: $repository_id,
                path: $path
            })
            """,
            repository_id=repository_id,
            path=path,
        )
    def create_declares(
        self,
        repository_id: str,
        file_path: str,
        qualified_name: str,
    ):

        self.execute(
            """
            MATCH (f:File {
                repository_id: $repository_id,
                path: $file_path
            })

            MATCH (n {
                repository_id: $repository_id,
                qualified_name: $qualified_name
            })

            MERGE (f)-[:DECLARES]->(n)
            """,
            repository_id=repository_id,
            file_path=file_path,
            qualified_name=qualified_name,
        )

    def create_has_method(
        self,
        repository_id: str,
        class_name: str,
        method_name: str,
    ):

        self.execute(
            """
            MATCH (c:Class {
                repository_id: $repository_id,
                qualified_name: $class_name
            })

            MATCH (m:Function {
                repository_id: $repository_id,
                qualified_name: $method_name
            })

            MERGE (c)-[:HAS_METHOD]->(m)
            """,
            repository_id=repository_id,
            class_name=class_name,
            method_name=method_name,
        )
    def merge_module(
        self,
        repository_id: str,
        module: str,
    ):

        package = module.split(".")[0]

        is_internal = module.startswith("app")

        self.execute(
            """
            MERGE (m:Module {
                repository_id: $repository_id,
                name: $module
            })

            SET
                m.package = $package,
                m.is_internal = $is_internal
            """,
            repository_id=repository_id,
            module=module,
            package=package,
            is_internal=is_internal,
        )








    def create_import(
        self,
        repository_id: str,
        file_path: str,
        module: str,
        symbol: str | None,
        alias: str | None,
    ):

        self.execute(
            """
            MATCH (f:File {
                repository_id:$repository_id,
                path:$file_path
            })

            MATCH (m:Module {
                repository_id:$repository_id,
                name:$module
            })

            CREATE (f)-[r:IMPORTS]->(m)

            SET
                r.symbol=$symbol,
                r.alias=$alias
            """,
            repository_id=repository_id,
            file_path=file_path,
            module=module,
            symbol=symbol,
            alias=alias,
        )
    def create_belongs_to(
        self,
        repository_id: str,
        qualified_name: str,
    ):

        module = ".".join(
            qualified_name.split(".")[:-1]
        )

        if not module:
            return

        self.merge_module(
            repository_id,
            module,
        )

        self.execute(
            """
            MATCH (f:ExternalFunction {
                repository_id:$repository_id,
                qualified_name:$qualified_name
            })

            MATCH (m:Module {
                repository_id:$repository_id,
                name:$module
            })

            MERGE (f)-[:BELONGS_TO]->(m)
            """,
            repository_id=repository_id,
            qualified_name=qualified_name,
            module=module,
        )

    def clear_database(self):

        self.execute(
            """
            MATCH (n)

            DETACH DELETE n
            """
        )
    def create_vector_indexes(self):

        self.execute(
            """
            CREATE VECTOR INDEX function_embeddings
            IF NOT EXISTS

            FOR (f:Function)

            ON (f.embedding)

            OPTIONS {

                indexConfig: {

                    `vector.dimensions`: 384,

                    `vector.similarity_function`: 'cosine'

                }

            }
            """
        )

        self.execute(
            """
            CREATE VECTOR INDEX class_embeddings
            IF NOT EXISTS

            FOR (c:Class)

            ON (c.embedding)

            OPTIONS {

                indexConfig: {

                    `vector.dimensions`: 384,

                    `vector.similarity_function`: 'cosine'

                }

            }
            """
        )
    def update_embedding(
        self,
        repository_id: str,
        qualified_name: str,
        embedding: list[float],
    ):

        self.execute(
            """
            MATCH (n {
                repository_id:$repository_id,
                qualified_name:$qualified_name
            })

            SET
                n.embedding=$embedding
            """,
            repository_id=repository_id,
            qualified_name=qualified_name,
            embedding=embedding,
        )


    def retrieve_context(
        self,
        repository_id: str,
        embedding: list[float],
        limit: int = 5,
        hops: int = 1,
    ):

        query = f"""
        CALL {{
            CALL db.index.vector.queryNodes(
                'function_embeddings',
                $limit,
                $embedding
            )
            YIELD node, score

            WHERE node.repository_id = $repository_id

            RETURN node, score

            UNION

            CALL db.index.vector.queryNodes(
                'class_embeddings',
                $limit,
                $embedding
            )
            YIELD node, score

            WHERE node.repository_id = $repository_id

            RETURN node, score
        }}

        WITH collect(DISTINCT node) AS seeds

        UNWIND seeds AS seed

        WITH seed
        WHERE seed.repository_id = $repository_id

        MATCH path=(seed)-[*0..{hops}]-(neighbor)

        WHERE neighbor.repository_id = $repository_id

        WITH
            collect(DISTINCT neighbor) AS nodes,
            collect(DISTINCT relationships(path)) AS rel_lists

        UNWIND rel_lists AS rel_list
        UNWIND rel_list AS rel

        RETURN
            nodes,
            collect(
                DISTINCT {{
                    source: coalesce(
                        startNode(rel).qualified_name,
                        startNode(rel).name,
                        startNode(rel).path
                    ),
                    target: coalesce(
                        endNode(rel).qualified_name,
                        endNode(rel).name,
                        endNode(rel).path
                    ),
                    type: type(rel)
                }}
            ) AS edges
        """

        with self.driver.session() as session:

            record = session.run(
                query,
                repository_id=repository_id,
                embedding=embedding,
                limit=limit,
            ).single()

            if record is None:
                return GraphContext(
                    nodes=[],
                    edges=[],
                )

            nodes = []

            for node in record["nodes"]:
                nodes.append(
                    GraphNode(
                        qualified_name=node.get("qualified_name"),
                        labels=list(node.labels),
                        properties=dict(node),
                    )
                )

            edges = []

            for edge in record["edges"]:

                if edge["source"] is None or edge["target"] is None:
                    continue

                edges.append(
                    GraphEdge(
                        source=edge["source"],
                        target=edge["target"],
                        type=edge["type"],
                    )
                )

            return GraphContext(
                nodes=nodes,
                edges=edges,
            )