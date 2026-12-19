       IDENTIFICATION DIVISION.
       PROGRAM-ID. TABLES.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 WS-I PIC 9 VALUE 0.
       01 WS-MONTHS.
          05 WS-AMT PIC 9(3) OCCURS 3 TIMES.
       01 WS-AMT-TEXT REDEFINES WS-MONTHS PIC X(9).
       01 WS-ITEMS.
          05 WS-ITEM OCCURS 2 TIMES.
             10 WS-PRICE PIC 9(2)V9.
             10 WS-QTY PIC S99.
       01 WS-ITEMS-TEXT REDEFINES WS-ITEMS PIC X(10).
       01 WS-PACK.
          05 WS-PK PIC S9(3) COMP-3 OCCURS 2 TIMES.
       01 WS-RATES.
          05 WS-RATE PIC 99 VALUE 7 OCCURS 2 TIMES.
       01 WS-TOTAL PIC 9(5) VALUE 0.
       01 WS-OUT PIC X(6).
       PROCEDURE DIVISION.
       MAIN-PARA.
           INITIALIZE WS-MONTHS
           DISPLAY 'INIT [' WS-AMT-TEXT ']'
           MOVE 5 TO WS-AMT(1)
           MOVE 42 TO WS-AMT(2)
           ADD 1 TO WS-AMT(3)
           DISPLAY 'AMT [' WS-AMT-TEXT ']'
           MOVE WS-AMT(2) TO WS-TOTAL
           ADD WS-AMT(1) TO WS-TOTAL
           DISPLAY 'TOTAL ' WS-TOTAL
           MOVE WS-AMT(3) TO WS-OUT
           DISPLAY '[' WS-OUT ']'
           MOVE 'ABC' TO WS-AMT-TEXT(4:3)
           PERFORM VARYING WS-I FROM 1 BY 1 UNTIL WS-I > 3
               IF WS-AMT(WS-I) IS NUMERIC
                   DISPLAY 'ELEM ' WS-I ' OK'
               ELSE
                   DISPLAY 'ELEM ' WS-I ' BAD'
               END-IF
           END-PERFORM
           INITIALIZE WS-ITEMS
           MOVE 12.5 TO WS-PRICE(1)
           MOVE -5 TO WS-QTY(1)
           MOVE 99 TO WS-PRICE(2)
           MOVE 3 TO WS-QTY(2)
           DISPLAY 'ITEMS [' WS-ITEMS-TEXT ']'
           DISPLAY 'P1 ' WS-PRICE(1) ' P2 ' WS-PRICE(2)
           DISPLAY 'Q1 ' WS-QTY(1) ' Q2 ' WS-QTY(2)
           IF WS-QTY(1) IS NUMERIC
               DISPLAY 'QTY1 OK'
           ELSE
               DISPLAY 'QTY1 BAD'
           END-IF
           MOVE 123 TO WS-PK(1)
           MOVE -45 TO WS-PK(2)
           DISPLAY 'PK ' WS-PK(1) ' ' WS-PK(2)
           DISPLAY 'RATES ' WS-RATE(1) WS-RATE(2)
           STOP RUN.
