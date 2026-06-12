from logger import logger


def query_chain(chain, user_input: str):

    try:
        logger.debug(f"Running chain for input: {user_input}")

        # Run the LCEL chain — returns answer string directly.
        # The chain: retriever -> format_docs -> prompt -> llm -> StrOutputParser
        response = chain.invoke(user_input)

        logger.debug("Chain response received")

        return response

    except Exception as e:
        logger.exception(f"Error in query chain: {e}")
        raise e