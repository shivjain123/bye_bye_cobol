       IDENTIFICATION DIVISION.
       PROGRAM-ID. FILEREAD.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT NUM-FILE ASSIGN TO 'numbers.txt'
               ORGANIZATION IS LINE SEQUENTIAL
               FILE STATUS IS WS-FS.
           SELECT SUM-FILE ASSIGN TO 'sum.txt'
               ORGANIZATION IS LINE SEQUENTIAL.
       DATA DIVISION.
       FILE SECTION.
       FD NUM-FILE.
       01 NUM-REC PIC 9(5).
       FD SUM-FILE.
       01 SUM-REC PIC X(20).
       WORKING-STORAGE SECTION.
       01 WS-FS PIC XX.
       01 WS-EOF PIC X VALUE 'N'.
       01 WS-TOTAL PIC 9(7) VALUE 0.
       01 WS-COUNT PIC 999 VALUE 0.
       01 WS-IN.
          05 WS-NUM PIC 9(5).
       01 WS-OUT.
          05 WS-LABEL PIC X(6).
          05 WS-SUM PIC 9(7).
       PROCEDURE DIVISION.
       MAIN-PARA.
           OPEN OUTPUT NUM-FILE
           MOVE 42 TO NUM-REC
           WRITE NUM-REC
           MOVE 8 TO NUM-REC
           WRITE NUM-REC
           MOVE 150 TO NUM-REC
           WRITE NUM-REC
           CLOSE NUM-FILE
           OPEN INPUT NUM-FILE
           PERFORM UNTIL WS-EOF = 'Y'
               READ NUM-FILE INTO WS-IN
                   AT END
                       MOVE 'Y' TO WS-EOF
                   NOT AT END
                       ADD WS-NUM TO WS-TOTAL
                       ADD 1 TO WS-COUNT
               END-READ
           END-PERFORM
           DISPLAY 'LAST STATUS ' WS-FS
           CLOSE NUM-FILE
           OPEN OUTPUT SUM-FILE
           MOVE 'TOTAL ' TO WS-LABEL
           MOVE WS-TOTAL TO WS-SUM
           WRITE SUM-REC FROM WS-OUT
           CLOSE SUM-FILE
           DISPLAY 'COUNT ' WS-COUNT
           STOP RUN.