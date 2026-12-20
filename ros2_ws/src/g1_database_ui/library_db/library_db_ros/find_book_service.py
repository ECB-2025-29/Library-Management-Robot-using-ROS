import os
import sqlite3
from pathlib import Path

import rclpy
from rclpy.node import Node
from library_interfaces.srv import FindBook


class FindBookService(Node):

    def __init__(self):
        super().__init__('find_book_service')

        self.declare_parameter('database_path', '')
        configured_path = self.get_parameter('database_path').value

        if configured_path:
            self.database_path = Path(configured_path).expanduser()

        elif os.environ.get('LIBRARY_DB_PATH'):
            self.database_path = Path(
                os.environ['LIBRARY_DB_PATH']
            ).expanduser()

        else:
            source_file = Path(__file__).resolve()
            candidates = [
                parent / 'scripts' / 'library_db' / 'library.db'
                for parent in (Path.cwd(), *source_file.parents)
            ]

            self.database_path = next(
                (path for path in candidates if path.is_file()),
                candidates[0]
            )

        self.service = self.create_service(
            FindBook,
            '/library/find_book',
            self.find_book_callback
        )

        self.get_logger().info(
            f'Find Book service ready. Database: {self.database_path}'
        )

    def find_book_callback(self, request, response):
        title = request.title.strip()
        author = request.author.strip()

        response.found = False
        response.shelf = ''

        if not title:
            response.message = 'Please provide a book title.'
            return response

        if not self.database_path.is_file():
            response.message = (
                f'Database file not found: {self.database_path}'
            )
            self.get_logger().error(response.message)
            return response

        try:
            with sqlite3.connect(
                self.database_path,
                timeout=5
            ) as connection:
                cursor = connection.cursor()

                if author:
                    cursor.execute(
                        """
                        SELECT book_name, author, shelf_number, row_number
                        FROM books
                        WHERE LOWER(TRIM(book_name)) = LOWER(?)
                        AND LOWER(TRIM(COALESCE(author, ''))) = LOWER(?)
                        LIMIT 1
                        """,
                        (title, author)
                    )
                else:
                    cursor.execute(
                        """
                        SELECT book_name, author, shelf_number, row_number
                        FROM books
                        WHERE LOWER(TRIM(book_name)) = LOWER(?)
                        LIMIT 1
                        """,
                        (title,)
                    )

                book = cursor.fetchone()

            if book:
                book_name, book_author, shelf_number, row_number = book

                response.found = True
                response.shelf = f'{shelf_number}, Row {row_number}'
                response.message = (
                    f'Book found: {book_name} by {book_author}. '
                    f'Location: Shelf {shelf_number}, Row {row_number}.'
                )

                self.get_logger().info(response.message)

            else:
                response.message = (
                    f'Book "{title}" was not found in the library.'
                )
                self.get_logger().info(response.message)

        except sqlite3.Error as error:
            response.message = f'Database error: {error}'
            self.get_logger().error(response.message)

        return response


def main(args=None):
    rclpy.init(args=args)
    node = FindBookService()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
