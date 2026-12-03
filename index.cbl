       IDENTIFICATION DIVISION.
       PROGRAM-ID. INDEXTEST.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 WS-TABLE.
          05 WS-ITEM  PIC X(5) OCCURS 3 TIMES
                      INDEXED BY WS-IDX.
       01 WS-NUMS.
          05 WS-NUM   PIC 9 OCCURS 3 INDEXED BY NUM-A NUM-B.
       01 WS-COUNT    PIC 9.
       PROCEDURE DIVISION.
       MAIN-PARA.
           MOVE 'ONE  ' TO WS-ITEM(1).
           MOVE 'TWO  ' TO WS-ITEM(2).
           MOVE 'THREE' TO WS-ITEM(3).
           MOVE 0 TO WS-COUNT.
           PERFORM VARYING WS-IDX FROM 1 BY 1 UNTIL WS-IDX > 3
               ADD 1 TO WS-COUNT
               DISPLAY "ITEM " WS-COUNT " = [" WS-ITEM(WS-IDX) "]"
           END-PERFORM.
           PERFORM VARYING NUM-B FROM 1 BY 1 UNTIL NUM-B > 3
               MOVE 7 TO WS-NUM(NUM-B)
           END-PERFORM.
           DISPLAY "N1=[" WS-NUM(1) "] N3=[" WS-NUM(3) "]".
           STOP RUN.