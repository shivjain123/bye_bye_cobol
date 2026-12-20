       IDENTIFICATION DIVISION.
       PROGRAM-ID. TABSEARCH.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 WS-TABLE.
          05 WS-ITEM OCCURS 4 TIMES
                ASCENDING KEY IS WS-CODE
                INDEXED BY IX.
             10 WS-CODE PIC X(2).
             10 WS-PRICE PIC 9(3).
       01 WS-N PIC 9 VALUE 0.
       PROCEDURE DIVISION.
       MAIN-PARA.
           MOVE 'AA' TO WS-CODE(1)
           MOVE 10 TO WS-PRICE(1)
           MOVE 'BB' TO WS-CODE(2)
           MOVE 20 TO WS-PRICE(2)
           MOVE 'CC' TO WS-CODE(3)
           MOVE 30 TO WS-PRICE(3)
           MOVE 'DD' TO WS-CODE(4)
           MOVE 40 TO WS-PRICE(4)
           SET IX TO 1
           SEARCH WS-ITEM
               AT END
                   DISPLAY 'S1 NOT FOUND'
               WHEN WS-CODE(IX) = 'CC'
                   DISPLAY 'S1 FOUND ' WS-CODE(IX) ' ' WS-PRICE(IX)
           END-SEARCH
           SET IX TO 1
           SEARCH WS-ITEM
               AT END
                   DISPLAY 'S2 NOT FOUND'
               WHEN WS-CODE(IX) = 'ZZ'
                   DISPLAY 'S2 FOUND'
           END-SEARCH
           SET IX TO 3
           SEARCH WS-ITEM
               AT END
                   DISPLAY 'S3 NOT FOUND'
               WHEN WS-CODE(IX) = 'BB'
                   DISPLAY 'S3 FOUND'
           END-SEARCH
           SET IX TO 1
           SEARCH WS-ITEM
               WHEN WS-PRICE(IX) > 25
                   DISPLAY 'S4 PRICE ' WS-CODE(IX)
               WHEN WS-CODE(IX) = 'BB'
                   DISPLAY 'S4 BB'
           END-SEARCH
           SET IX TO 1
           SEARCH WS-ITEM
               WHEN WS-CODE(IX) = 'QQ'
                   DISPLAY 'S5 FOUND'
           END-SEARCH
           DISPLAY 'S5 DONE'
           SET IX TO 1
           SEARCH WS-ITEM
               WHEN WS-CODE(IX) = 'BB'
                    AND WS-PRICE(IX) = 20
                   DISPLAY 'S6 BB AND 20'
           END-SEARCH
           SEARCH ALL WS-ITEM
               AT END
                   DISPLAY 'A1 NOT FOUND'
               WHEN WS-CODE(IX) = 'DD'
                   DISPLAY 'A1 FOUND ' WS-PRICE(IX)
           END-SEARCH
           SEARCH ALL WS-ITEM
               AT END
                   DISPLAY 'A2 NOT FOUND'
               WHEN WS-CODE(IX) = 'EE'
                   DISPLAY 'A2 FOUND'
           END-SEARCH
           MOVE 0 TO WS-N
           SET IX TO 1
           SEARCH WS-ITEM VARYING WS-N
               WHEN WS-CODE(IX) = 'CC'
                   DISPLAY 'V ' WS-N
           END-SEARCH
           SET IX TO 2
           SEARCH WS-ITEM
               WHEN WS-CODE(IX) = 'DD'
                   DISPLAY 'P1 FOUND'.
           DISPLAY 'P1 DONE'
           SET IX TO 1
           SEARCH WS-ITEM AT END DISPLAY 'I NOT FOUND'
               WHEN WS-CODE(IX) = 'AA' DISPLAY 'I FOUND AA'
           END-SEARCH
           STOP RUN.
