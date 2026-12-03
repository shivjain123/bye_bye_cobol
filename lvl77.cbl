       IDENTIFICATION DIVISION.
       PROGRAM-ID. LVL77.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 WS-TABLE.
          05 WS-ITEM  PIC X(5) OCCURS 3.
       77 WS-LIMIT    PIC 9(3) VALUE 3.
       77 WS-TOTAL    PIC 9(3) VALUE 0.
       01 WS-I        PIC 9 VALUE 0.
       PROCEDURE DIVISION.
       MAIN-PARA.
           MOVE 'ONE  ' TO WS-ITEM(1).
           MOVE 'TWO  ' TO WS-ITEM(2).
           MOVE 'THREE' TO WS-ITEM(3).
           PERFORM VARYING WS-I FROM 1 BY 1 UNTIL WS-I > WS-LIMIT
               ADD 1 TO WS-TOTAL
           END-PERFORM.
           DISPLAY "TOTAL=[" WS-TOTAL "] LIMIT=[" WS-LIMIT "]".
           IF WS-TOTAL = WS-LIMIT
               DISPLAY "EQUAL"
           END-IF.
           DISPLAY "LAST=[" WS-ITEM(3) "]".
           STOP RUN.