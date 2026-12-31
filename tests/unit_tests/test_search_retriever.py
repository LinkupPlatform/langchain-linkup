import pytest
from httpx import Response
from langchain_core.documents import Document
from pytest_mock import MockerFixture

from langchain_linkup import LinkupSearchRetriever

# NOTE: there is no retriever integration in langchain-tests to this date (version 0.3.4), so we
# need to implement tests manually


@pytest.mark.asyncio
@pytest.mark.parametrize("use_async", [False, True])
async def test_retrieve_text_and_image_results(
    mocker: MockerFixture, linkup_api_key: str, use_async: bool
) -> None:
    image = {"type": "image", "name": "Map", "url": "https://example.com/map.png"}
    text = {
        "type": "text",
        "name": "Guide",
        "url": "https://example.com/guide",
        "favicon": "https://example.com/favicon.ico",
        "content": "Directions",
    }
    mocker.patch(
        "linkup.LinkupClient._async_request" if use_async else "linkup.LinkupClient._request",
        return_value=Response(status_code=200, json={"results": [image, text]}),
    )
    retriever = LinkupSearchRetriever(
        linkup_api_key=linkup_api_key, depth="standard", include_image=True
    )

    documents = await retriever.ainvoke("map") if use_async else retriever.invoke("map")

    assert documents == [
        Document(page_content="Map", metadata=image),
        Document(page_content="Directions", metadata={"name": text["name"], "url": text["url"]}),
    ]


def test_get_relevant_document(mocker: MockerFixture, linkup_api_key: str) -> None:
    mocker.patch(
        "linkup.LinkupClient._request",
        return_value=Response(
            status_code=200,
            json={
                "results": [
                    {
                        "type": "text",
                        "name": "foo",
                        "url": "http://foo",
                        "favicon": "http://foo/favicon.ico",
                        "content": "foo",
                    }
                ]
            },
        ),
    )

    retriever = LinkupSearchRetriever(linkup_api_key=linkup_api_key, depth="standard")
    documents: list[Document] = retriever.invoke(input="This is a query")

    assert len(documents) == 1
    assert documents[0].metadata["name"] == "foo"
    assert documents[0].metadata["url"] == "http://foo"
    assert documents[0].page_content == "foo"


@pytest.mark.asyncio
async def test_aget_relevant_documents(mocker: MockerFixture, linkup_api_key: str) -> None:
    mocker.patch(
        "linkup.LinkupClient._async_request",
        return_value=Response(
            status_code=200,
            json={
                "results": [
                    {
                        "type": "text",
                        "name": "foo",
                        "url": "http://foo",
                        "favicon": "http://foo/favicon.ico",
                        "content": "foo",
                    }
                ]
            },
        ),
    )

    retriever = LinkupSearchRetriever(linkup_api_key=linkup_api_key, depth="standard")
    documents: list[Document] = await retriever.ainvoke(input="This is a query")

    assert len(documents) == 1
    assert documents[0].metadata["name"] == "foo"
    assert documents[0].metadata["url"] == "http://foo"
    assert documents[0].page_content == "foo"
