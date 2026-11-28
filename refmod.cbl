       IDENTIFICATION DIVISION.
       PROGRAM-ID. REFMODTEST.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 WS-REC          PIC X(10).
       01 WS-LEN          PIC 9(2).
       01 WS-SRC          PIC X(10).
       PROCEDURE DIVISION.
           MOVE '..........' TO WS-REC.
           MOVE 'ABCDEFGHIJ' TO WS-SRC.
           MOVE 3 TO WS-LEN.
           MOVE WS-SRC TO WS-REC(2:WS-LEN).
           DISPLAY 'A: ' WS-REC.
           MOVE 'ZZ' TO WS-REC(9:2).
           DISPLAY 'B: ' WS-REC.
           MOVE 'Q' TO WS-REC(1:1).
           DISPLAY 'C: ' WS-REC.
           STOP RUN.