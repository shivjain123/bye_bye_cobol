       IDENTIFICATION DIVISION.
       PROGRAM-ID. INITTEST.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 WS-REC.
          05 WS-NAME     PIC X(05).
          05 WS-COUNT    PIC 9(03).
          05 WS-AMOUNT   PIC S9(04)V99.
          05 WS-CODE     PIC X(02).
       01 WS-TABLE.
          05 WS-ITEM OCCURS 3 TIMES.
             10 WS-ITEM-QTY  PIC 9(02).
       PROCEDURE DIVISION.
           MOVE 'ABCDE' TO WS-NAME.
           MOVE 123 TO WS-COUNT.
           MOVE 45.67 TO WS-AMOUNT.
           MOVE 'ZZ' TO WS-CODE.
           MOVE 9 TO WS-ITEM-QTY(1).
           DISPLAY 'BEFORE: [' WS-NAME '][' WS-CODE ']'.
           IF WS-COUNT > 0
               DISPLAY 'COUNT SET'
           END-IF.
           IF WS-AMOUNT > 0
               DISPLAY 'AMOUNT SET'
           END-IF.
           IF WS-ITEM-QTY(1) > 0
               DISPLAY 'QTY SET'
           END-IF.
           INITIALIZE WS-REC.
           INITIALIZE WS-TABLE.
           DISPLAY 'AFTER : [' WS-NAME '][' WS-CODE ']'.
           IF WS-COUNT = 0
               DISPLAY 'COUNT ZERO'
           END-IF.
           IF WS-AMOUNT = 0
               DISPLAY 'AMOUNT ZERO'
           END-IF.
           IF WS-ITEM-QTY(1) = 0
               DISPLAY 'QTY ZERO'
           END-IF.
           STOP RUN.